import logging
import os
import sys
import uuid
from typing import Any, Optional

import geonamescache
import requests
from cachetools import TTLCache
from databricks import sql
from databricks.sdk import WorkspaceClient
from databricks.sdk.core import Config
from flask import Flask, g, jsonify, render_template, request

# used for logging and User-Agent identification
APP_NAME = os.environ.get("DATABRICKS_APP_NAME", "weather-app")

# run the SQL to save lookups to table
DATABRICKS_WAREHOUSE_ID = os.environ.get("DATABRICKS_WAREHOUSE_ID", "")

# full name (3 levels) of lookup storage table
APP_TABLE = os.environ.get("APP_TABLE", "")

# AirNow air quality — enabled when AIRNOW_SECRET is configured.
# Value is the Unity Catalog secret path (catalog.schema.secret_name) holding
# the AirNow API key.  Resolved at runtime via the SDK so the key can be
# rotated without redeploying the app.
AIRNOW_SECRET = os.environ.get("AIRNOW_SECRET", "")
AIRNOW_API_BASE = "https://www.airnowapi.org/aq/observation/current/ziplatLong"

# NWS endpoints and identification
NWS_API_BASE = "https://api.weather.gov"

# NWS does not require an API key, but it does require an identifying
# User-Agent — overriden per deployment via app.yaml so each instance is
# distinguishable to NWS in case they need to contact us about misuse
NWS_USER_AGENT = os.environ.get(
    "NWS_USER_AGENT",
    f"{APP_NAME} (https://www.databricks.com)",
)

# increase if needed (ie average fetch time is found to exceed this value)
# longer timeouts mean app potentially hangs for longer waiting for a response
REQUEST_TIMEOUT = 5

# observation cache TTL (don't make the same NWS call within 5 minutes);
# station mapping for a given grid is essentially static so we hold it longer
OBSERVATION_TTL_SECONDS = 300
STATION_TTL_SECONDS = 24 * 60 * 60
CACHE_MAXSIZE = 256

# some nearby stations are RAWS / fire-weather installations that return null
# values for standard observation fields — when we hit one, walk past it and
# try the next-closest station, up to this many attempts
MAX_STATIONS_TO_TRY = 5

# configure logging to stdout
logger = logging.getLogger(APP_NAME)
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)
    handler.setFormatter(
        logging.Formatter("[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s")
    )
    logger.addHandler(handler)

# note: for production, would be wise to upgrade to a JSON logger which makes
# log records machine-parseable but less human-friendly
# from pythonjsonlogger import jsonlogger
# _handler = logging.StreamHandler()
# _handler.setFormatter(jsonlogger.JsonFormatter(
#     "%(asctime)s %(name)s %(levelname)s %(message)s %(event)s %(request_id)s %(user)s"
# ))
# logger.addHandler(_handler)

# build US-city indexes for offline geocoding (primary names + GeoNames'
# bundled alternate names, so "New York", "NYC", "Big Apple" all resolve to
# the same record whose primary name is actually "New York City")
_gc = geonamescache.GeonamesCache()
_US_CITIES_BY_NAME: dict[str, list[dict[str, Any]]] = {}
_US_CITIES_BY_ALTNAME: dict[str, list[dict[str, Any]]] = {}
for _city in _gc.get_cities().values():
    if _city["countrycode"] != "US":
        continue
    _US_CITIES_BY_NAME.setdefault(_city["name"].lower(), []).append(_city)
    for _alt in _city.get("alternatenames", []):
        _US_CITIES_BY_ALTNAME.setdefault(_alt.lower(), []).append(_city)

# init caches, shared HTTP session, Flask, and Databricks Config (for OAuth refresh)
stations_cache:    TTLCache = TTLCache(maxsize=CACHE_MAXSIZE, ttl=STATION_TTL_SECONDS)
observation_cache: TTLCache = TTLCache(maxsize=CACHE_MAXSIZE, ttl=OBSERVATION_TTL_SECONDS)

session = requests.Session()
session.headers.update({
    "User-Agent": NWS_USER_AGENT,
    "Accept": "application/geo+json",
})

app = Flask(__name__)
cfg = Config()
ws = WorkspaceClient()

logger.info(
    "weather app initialized us_cities=%d observation_ttl_seconds=%s station_ttl_seconds=%s max_stations=%d airnow=%s",
    len(_US_CITIES_BY_NAME),
    OBSERVATION_TTL_SECONDS,
    STATION_TTL_SECONDS,
    MAX_STATIONS_TO_TRY,
    "enabled" if AIRNOW_SECRET else "disabled",
)


# get a SQL connector connection using the SQL warehouse
def get_connection():
    return sql.connect(
        server_hostname=cfg.host,
        http_path=f"/sql/1.0/warehouses/{DATABRICKS_WAREHOUSE_ID}",
        credentials_provider=lambda: cfg.authenticate
    )


# store a lookup audit record
def store_weather(city: str, result: dict):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            # parameterizing SQL where possible mitigates risk of SQL injection, especially when values
            # are coming from an untrusted source (one we don't control) which, in this case, they do.
            # IDENTIFIER(?) is the canonical way to parameterize a table name — interpolating it via
            # an f-string would silently widen the injection surface even with the values parameterized.
            cursor.execute(
                """
                INSERT INTO IDENTIFIER(?) (
                request_id, requested_at, requested_by, city_query, resolved_location,
                temperature, temperature_unit, condition, humidity, wind_speed, wind_unit, source
                )
                VALUES (?, current_timestamp(), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                APP_TABLE,
                g.request_id,
                g.user_email,
                city,
                result["location"],
                result["temperature"],
                result["temperature_unit"],
                result["condition"],
                result["humidity"],
                result["wind_speed"],
                result["wind_unit"],
                result["source"],
                ),
            )


# helper functions

def c_to_f(value: Optional[float]) -> Optional[int]:
    return round(value * 9 / 5 + 32) if value is not None else None


def kmh_to_mph(value: Optional[float]) -> Optional[int]:
    return round(value * 0.621371) if value is not None else None


_COMPASS_POINTS = [
    "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
]


def degrees_to_compass(degrees: Optional[float]) -> Optional[str]:
    if degrees is None:
        return None
    return _COMPASS_POINTS[int((degrees + 11.25) % 360 / 22.5)]


def geocode_us_city(query: str) -> dict[str, Any]:
    """Resolve a free-text US city name to a city record with lat/lon.

    Primary-name matches win over alternate-name matches; among multiple
    primary matches, disambiguates by population.
    """
    key = query.strip().lower()
    matches = _US_CITIES_BY_NAME.get(key) or _US_CITIES_BY_ALTNAME.get(key) or []
    if not matches:
        raise LookupError(
            f"No US city found matching '{query}'. NWS only covers US locations."
        )
    best = max(matches, key=lambda c: c["population"])
    return {
        "name":  best["name"],
        "state": best.get("admin1code", ""),
        "lat":   best["latitude"],
        "lon":   best["longitude"],
    }


def get_stations(lat: float, lon: float) -> list[str]:
    """Resolve lat/lon to an ordered list of nearby NWS station identifiers.

    Two-step NWS lookup: /points/{lat},{lon} → observationStations URL → list
    of stations sorted closest-first.
    """
    key = (round(lat, 4), round(lon, 4))
    if key in stations_cache:
        return stations_cache[key]

    response = session.get(f"{NWS_API_BASE}/points/{lat},{lon}", timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    stations_url = response.json()["properties"]["observationStations"]

    response = session.get(stations_url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    features = response.json().get("features", [])
    if not features:
        raise ValueError("No observation stations found near this location.")
    station_ids = [f["properties"]["stationIdentifier"] for f in features]

    stations_cache[key] = station_ids
    return station_ids


def cache_key(query: str) -> str:
    return query.strip().lower()


# call out to NWS for current observations, honouring caching policy
def fetch_observation(query: str) -> dict[str, Any]:
    key = cache_key(query)

    # check cache and return a copy of the cached result so request-scoped
    # fields don't get baked into the cache entry
    if key in observation_cache:
        logger.info(
            "Weather cache hit request_id=%s city=%r user=%r",
            g.request_id,
            query,
            g.user_email,
            extra={
                "event": "weather.cache.hit",
                "request_id": g.request_id,
                "user": g.user_email,
                "city": query,
            },
        )

        result = dict(observation_cache[key])
        result["request_id"] = g.request_id
        result["user_email"] = g.user_email
        result["served_from_cache"] = True
        return result

    logger.info(
        "Weather cache miss request_id=%s city=%r user=%r",
        g.request_id,
        query,
        g.user_email,
        extra={
            "event": "weather.cache.miss",
            "request_id": g.request_id,
            "user": g.user_email,
            "city": query,
        },
    )

    # offline geocode → NWS station list (cached per grid)
    city = geocode_us_city(query)
    station_ids = get_stations(city["lat"], city["lon"])

    # walk the station list until we find one reporting a real temperature.
    # the closest station is sometimes a RAWS / fire-weather / specialty
    # station that returns every value as null — skip those and try the next.
    shaped = None
    for station_id in station_ids[:MAX_STATIONS_TO_TRY]:
        try:
            response = session.get(
                f"{NWS_API_BASE}/stations/{station_id}/observations/latest",
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
        except requests.HTTPError:
            continue

        obs = response.json().get("properties", {})
        if (obs.get("temperature") or {}).get("value") is None:
            logger.info(
                "Station silent request_id=%s station_id=%s; trying next",
                g.request_id,
                station_id,
                extra={
                    "event": "weather.station.silent",
                    "request_id": g.request_id,
                    "user": g.user_email,
                    "city": query,
                    "station_id": station_id,
                },
            )
            continue

        shaped = shape_observation_response(city, obs)
        break

    if shaped is None:
        raise ValueError(
            f"No NWS station near '{query}' is currently reporting observations."
        )

    # enrich with air quality when the AirNow secret is configured
    aq = fetch_air_quality(city["lat"], city["lon"])
    if aq:
        shaped["air_quality"] = aq

    # store the lookup result
    if APP_TABLE and DATABRICKS_WAREHOUSE_ID:
        store_weather(query, shaped)

        logger.info(
            "Weather lookup stored request_id=%s city=%r user=%r table=%s",
            g.request_id,
            query,
            g.user_email,
            APP_TABLE,
            extra={
                "event": "weather.lookup.stored",
                "request_id": g.request_id,
                "user": g.user_email,
                "city": query,
                "table": APP_TABLE,
            },
        )

    # cache copy of result (without request-scoped fields)
    observation_cache[key] = dict(shaped)

    shaped["request_id"] = g.request_id
    shaped["user_email"] = g.user_email
    shaped["served_from_cache"] = False

    return shaped


def shape_observation_response(city: dict[str, Any], obs: dict[str, Any]) -> dict[str, Any]:
    # each measurement is a dict {"value": X, "unitCode": ..., "qualityControl": ...}
    # the `or {}` keeps null/missing entries from blowing up the dereference
    temp_c        = (obs.get("temperature")       or {}).get("value")
    heat_index_c  = (obs.get("heatIndex")         or {}).get("value")
    wind_chill_c  = (obs.get("windChill")         or {}).get("value")
    wind_kmh      = (obs.get("windSpeed")         or {}).get("value")
    wind_deg      = (obs.get("windDirection")     or {}).get("value")
    humidity      = (obs.get("relativeHumidity")  or {}).get("value")

    # NWS populates heatIndex when hot and windChill when cold (mutually
    # exclusive); when neither applies, "feels like" is just the actual temp
    feels_like_c = heat_index_c if heat_index_c is not None else wind_chill_c
    if feels_like_c is None:
        feels_like_c = temp_c

    state = city.get("state", "")
    return {
        "location":         f"{city['name']}, {state}" if state else city["name"],
        "city":             city["name"],
        "state":            state,
        "condition":        obs.get("textDescription"),
        "temperature":      c_to_f(temp_c),
        "feels_like":       c_to_f(feels_like_c),
        "humidity":         round(humidity) if humidity is not None else None,
        "wind_speed":       kmh_to_mph(wind_kmh),
        "wind_direction":   degrees_to_compass(wind_deg),
        "units":            "imperial",
        "temperature_unit": "°F",
        "wind_unit":        "mph",
        "icon_url":         obs.get("icon"),
        "observed_at":      obs.get("timestamp"),
        "source":           "National Weather Service",
    }


# ---------------------------------------------------------------------------
# AirNow air quality (optional — enabled when AIRNOW_SECRET is set)
# ---------------------------------------------------------------------------

_airnow_resolved_key: Optional[str] = None


def _resolve_airnow_key() -> Optional[str]:
    """Read the AirNow API key from a Unity Catalog secret.

    Uses the Databricks SDK to resolve the UC secret path stored in
    AIRNOW_SECRET (catalog.schema.secret_name).  The value is held in
    a module-level variable so the SDK call only happens once.  Call
    _clear_airnow_key() on downstream auth failure to force a re-read —
    this lets the key be rotated without redeploying the app.
    """
    global _airnow_resolved_key
    if _airnow_resolved_key is not None:
        return _airnow_resolved_key
    if not AIRNOW_SECRET:
        return None
    try:
        secret = ws.secrets_uc.get_secret(
            full_name=AIRNOW_SECRET,
            include_value=True)
        value = secret.effective_value
        if value:
            _airnow_resolved_key = value
            return _airnow_resolved_key
        return None
    except Exception as exc:
        logger.warning(
            "UC secret resolution failed path=%s error=%r",
            AIRNOW_SECRET, repr(exc),
            extra={"event": "secret.resolution.failed", "secret_path": AIRNOW_SECRET},
        )
        return None


def _clear_airnow_key():
    """Clear the cached key so the next request re-reads from UC."""
    global _airnow_resolved_key
    _airnow_resolved_key = None


def fetch_air_quality(lat: float, lon: float) -> Optional[dict[str, Any]]:
    """Fetch current AQI from AirNow.  Returns None if unconfigured or on failure."""
    api_key = _resolve_airnow_key()
    if not api_key:
        return None

    # sentinel: setting the UC secret to "demo" returns a synthetic result
    # so learners can complete the secrets exercise without a real API key
    if api_key.strip().lower() == "demo":
        return {
            "aqi":            42,
            "category":       "Good",
            "parameter":      "PM2.5",
            "reporting_area": "Demo",
        }

    params = {
        "format": "application/json",
        "latitude": round(lat, 4),
        "longitude": round(lon, 4),
        "api_key": api_key,
    }

    try:
        # plain requests.get — not the shared session, which carries
        # NWS-specific Accept headers that AirNow doesn't expect
        resp = requests.get(AIRNOW_API_BASE, params=params, timeout=REQUEST_TIMEOUT)

        # auth failure → key may have been rotated; re-read and retry once
        if resp.status_code in (401, 403):
            logger.warning(
                "AirNow auth failed request_id=%s; re-reading secret",
                g.request_id,
                extra={"event": "airquality.auth.retry", "request_id": g.request_id},
            )
            _clear_airnow_key()
            api_key = _resolve_airnow_key()
            if not api_key:
                return None
            params["api_key"] = api_key
            resp = requests.get(AIRNOW_API_BASE, params=params, timeout=REQUEST_TIMEOUT)

        resp.raise_for_status()
        records = resp.json()
        if not records:
            return None

        # normalise keys to lowercase — AirNow docs and actual API
        # disagree on casing, so we fold once and move on
        records = [{k.lower(): v for k, v in r.items()} for r in records]

        # take the worst (highest AQI) across all reported pollutants
        worst = max(records, key=lambda r: r.get("nowcastaqi", 0) or 0)
        return {
            "aqi":            worst["nowcastaqi"],
            "category":       worst["aqicategoryname"],
            "parameter":      worst.get("parametername", "Unknown"),
            "reporting_area": worst.get("reportingareaname", ""),
        }
    except Exception as exc:
        # sanitize: requests.HTTPError includes the full URL (with API_KEY
        # query param) in its repr — strip it so the key never hits logs
        safe_error = str(exc).replace(api_key, "***") if api_key else str(exc)
        logger.warning(
            "AirNow fetch failed request_id=%s lat=%s lon=%s error=%s",
            g.request_id, lat, lon, safe_error,
            extra={
                "event": "airquality.fetch.failed",
                "request_id": g.request_id,
                "error": safe_error,
            },
        )
        return None


# assign request-scoped ID and user once per request so related log calls can include them
# (this makes it easier to correlate log messages)
@app.before_request
def assign_request_context():
    g.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    g.user_email = request.headers.get("x-forwarded-email", "unknown")


# ensure request id is returned in the response so frontend can display in event of error
# (helps with debugging and correlation)
@app.after_request
def add_request_id(response):
    response.headers["X-Request-ID"] = g.get("request_id", "unknown")
    return response


# serve frontend
@app.route("/")
def index():
    logger.info(
        "index requested request_id=%s user=%r",
        g.request_id,
        g.user_email,
        extra={
            "event": "index.requested",
            "request_id": g.request_id,
            "user": g.user_email,
        },
    )

    return render_template("index.html")


@app.route("/api/weather/conditions")
def weather_conditions():
    city = request.args.get("city", "").strip()

    if not city:
        logger.warning(
            "weather lookup rejected request_id=%s: missing city parameter",
            g.request_id,
            extra={
                "event": "weather.lookup.rejected",
                "request_id": g.request_id,
                "user": g.user_email,
                "reason": "missing_city",
            },
        )
        return jsonify({"error": "Query parameter 'city' is required."}), 400

    # structured log of a lookup request event
    logger.info(
        "Weather lookup requested request_id=%s city=%r user=%r",
        g.request_id,
        city,
        g.user_email,
        # extra info to inject into the log record
        # note: the current formatter won't display these fields, but for the future
        # it makes it easier to include them in plain text or JSON formatted logging
        extra={
            "event": "weather.lookup.requested",    # app-specific taxonomy
            "request_id": g.request_id,             # include request correlation ID
            "user": g.user_email,                   # include user making request
            "city": city,
        },
    )

    try:
        result = fetch_observation(city)
    except LookupError as exc:
        logger.warning(
            "geocode failed request_id=%s city=%r error=%r",
            g.request_id,
            city,
            str(exc),
            extra={
                "event": "weather.geocode.failed",
                "request_id": g.request_id,
                "user": g.user_email,
                "city": city,
            },
        )
        return jsonify({"error": str(exc)}), 404
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else "unknown"

        logger.warning(
            "weather api error request_id=%s status_code=%s",
            g.request_id,
            status_code,
            extra={
                "event": "weather.api.error",
                "request_id": g.request_id,
                "status_code": status_code,
                "user": g.user_email,
                "city": city,
            },
        )

        return jsonify({"error": f"NWS returned HTTP {status_code} for '{city}'."}), 502
    except requests.RequestException as exc:
        logger.error(
            "weather service unreachable request_id=%s error=%r",
            g.request_id,
            repr(exc),
            extra={
                "event": "weather.service.unreachable",
                "request_id": g.request_id,
                "error": repr(exc),
                "user": g.user_email,
                "city": city,
            },
        )

        return jsonify({"error": "Weather service is unreachable. Please try again."}), 503
    except ValueError as exc:
        logger.warning(
            "weather station exhausted request_id=%s city=%r error=%r",
            g.request_id,
            city,
            str(exc),
            extra={
                "event": "weather.station.exhausted",
                "request_id": g.request_id,
                "user": g.user_email,
                "city": city,
            },
        )
        return jsonify({"error": str(exc)}), 502

    logger.info(
        "Weather lookup succeeded request_id=%s location=%r temp=%s%s condition=%r humidity=%s wind=%s%s",
        g.request_id,
        result.get("location"),
        result.get("temperature"),
        result.get("temperature_unit"),
        result.get("condition"),
        result.get("humidity"),
        result.get("wind_speed"),
        result.get("wind_unit"),
        extra={
            "event": "weather.lookup.completed",
            "request_id": g.request_id,
            "user": g.user_email,
            "city": city,
        },
    )

    return jsonify(result)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("DATABRICKS_APP_PORT", "8000")),
        debug=False,
    )
