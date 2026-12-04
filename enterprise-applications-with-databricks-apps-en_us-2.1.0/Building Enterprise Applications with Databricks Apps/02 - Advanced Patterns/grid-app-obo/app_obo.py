import os
import sys
import json
import logging
from databricks import sql
from databricks.sdk.core import Config
from databricks_openai import DatabricksOpenAI
from flask import Flask, jsonify, render_template, request

DATABRICKS_APP_NAME = os.environ.get("DATABRICKS_APP_NAME", "grid-app")
DATABRICKS_WAREHOUSE_ID = os.environ.get("DATABRICKS_WAREHOUSE_ID", "")
APP_SCHEMA = os.environ.get("APP_SCHEMA", "")
SITE_OVERVIEW_VIEW = f"{APP_SCHEMA}.site_overview"
SITE_INCIDENT_DETAIL_VIEW = f"{APP_SCHEMA}.incidents"
SITE_MAINTENANCE_DETAIL_VIEW = f"{APP_SCHEMA}.maintenance_events"
AUDIT_LOG_TABLE = f"{APP_SCHEMA}.briefing_audit_log"
MODEL_SERVICE_NAME = os.environ.get("MODEL_SERVICE_NAME", "")

app = Flask(__name__)
cfg = Config()

# The LLM client authenticates as the app's service principal.
# Model serving is a stateless call (prompt in, text out) with no
# user-scoped data access, so the app's own identity is appropriate.
client = DatabricksOpenAI(use_ai_gateway=True)

logger = logging.getLogger(DATABRICKS_APP_NAME)
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter("[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s")
    )
    logger.addHandler(handler)


# ---------------------------------------------------------------------------
# Connection factories
#
# The app uses two distinct identities depending on the operation:
#
#   get_user_connection()
#       Reads the forwarded user token from the x-forwarded-access-token
#       header and passes it to the SQL connector. Every query executed on
#       this connection runs with the signed-in user's Unity Catalog grants,
#       row filters, and column masks.
#
#   get_app_connection()
#       Uses the app's service principal credentials (automatically injected
#       by the Databricks Apps runtime). Use this for operations that must
#       succeed regardless of the user's grants, or that access resources
#       users should not hold direct permissions on.
#
# A new connection is created per request. This is deliberate: connections
# carry identity, so reusing a pooled connection across users would execute
# queries under the wrong identity.
# ---------------------------------------------------------------------------

def get_user_connection():
    """Connect as the signed-in user (OBO)."""
    user_token = request.headers.get("x-forwarded-access-token")
    if not user_token:
        raise PermissionError(
            "No user token on request. "
            "Ensure the app declares the 'sql' scope in app.yaml "
            "and the user has consented."
        )
    return sql.connect(
        server_hostname=cfg.host,
        http_path=f"/sql/1.0/warehouses/{DATABRICKS_WAREHOUSE_ID}",
        access_token=user_token,
    )


def get_app_connection():
    """Connect as the app's service principal."""
    return sql.connect(
        server_hostname=cfg.host,
        http_path=f"/sql/1.0/warehouses/{DATABRICKS_WAREHOUSE_ID}",
        credentials_provider=lambda: cfg.authenticate,
    )


# ---------------------------------------------------------------------------
# Query helper
#
# A single function that accepts a connection factory, keeping identity
# selection visible at every call site. A code reviewer can grep for
# get_user_connection / get_app_connection to verify that each operation
# uses the correct identity.
# ---------------------------------------------------------------------------

def _rows_to_dicts(cursor):
    columns = [desc[0] for desc in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def query(connect, statement: str, params: tuple = ()):
    """Execute a query using the given connection factory.

    Pass get_user_connection to run as the signed-in user, or
    get_app_connection to run as the app's service principal.
    """
    with connect() as conn:
        with conn.cursor() as cursor:
            cursor.execute(statement, params)
            return _rows_to_dicts(cursor)


def query_llm(
    prompt: str,
    temperature: float = 0.0,
    system_prompt: str = """
You are an operations analyst for an electrical distribution company.
Your job is to help operators quickly identify what matters.
Do not repeat raw data unless it supports a risk, anomaly, or recommendation.
Be concise, practical, and action-oriented.
""",    
    max_tokens: int = 1024,
):
    response = client.responses.create(
        model=MODEL_SERVICE_NAME,
        max_output_tokens=max_tokens,
        input=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
    )

    return response.output_text


# ---------------------------------------------------------------------------
# Error handler
#
# If a route tries to act as the user but no token is present (e.g. the
# scope wasn't declared or the user hasn't consented), surface a clear 401
# rather than an unhandled 500.
# ---------------------------------------------------------------------------

@app.errorhandler(PermissionError)
def handle_permission_error(e):
    logger.warning("permission error: %s", e)
    return jsonify({"error": str(e)}), 401


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index_ai.html")


@app.route("/api/sites")
def get_sites():
    """List all sites visible to the signed-in user.

    Uses the user's identity so that Unity Catalog row filters restrict
    which sites are returned. A regional manager sees only their region;
    a global operator sees everything — no filtering logic in app code.
    """
    logger.info("site list requested")

    rows = query(get_user_connection, f"""
        SELECT
          site_id,
          site_name,
          region,
          site_type,
          city,
          state_province,
          capacity_mw,
          criticality,
          measured_at,
          load_mw,
          load_pct,
          voltage_kv,
          temperature_c,
          health_score,
          status,
          active_incidents,
          next_maintenance
        FROM {SITE_OVERVIEW_VIEW}
        ORDER BY
          CASE status
            WHEN 'Critical' THEN 1
            WHEN 'Warning' THEN 2
            WHEN 'Elevated' THEN 3
            ELSE 4
          END,
          load_pct DESC
    """)

    return jsonify(rows)


@app.route("/api/summary")
def get_summary():
    """Aggregate stats scoped to the user's visible sites.

    Because this runs as the user, the aggregates reflect only the sites
    the user is entitled to see. Two users with different row filters
    get different summary numbers — which is the correct behavior.
    """
    logger.info("summary requested")

    rows = query(get_user_connection, f"""
        SELECT
          COUNT(*) AS sites_monitored,
          SUM(CASE WHEN status = 'Critical' THEN 1 ELSE 0 END) AS critical_sites,
          SUM(active_incidents) AS active_incidents,
          ROUND(AVG(load_pct), 1) AS average_load_pct
        FROM {SITE_OVERVIEW_VIEW}
    """)

    return jsonify(rows[0])


@app.route("/api/sites/<site_id>")
def get_site(site_id):
    """Single site detail, scoped to the user's grants."""
    logger.info("site detail requested site_id=%s", site_id)

    rows = query(get_user_connection, 
        f"""
        SELECT *
        FROM {SITE_OVERVIEW_VIEW}
        WHERE site_id = ?
        """,
        (site_id,),
    )

    if not rows:
        return jsonify({"error": "Site not found"}), 404

    return jsonify(rows[0])


def fetch_site_details(site_id: str) -> dict | None:
    """Gather site, incident, and maintenance data as the signed-in user.

    All three queries carry the user's identity, so row filters and column
    masks apply consistently across the joined result.
    """
    site_rows = query(get_user_connection, 
        f"""
        SELECT *
        FROM {SITE_OVERVIEW_VIEW}
        WHERE site_id = ?
        """,
        (site_id,),
    )

    if not site_rows:
        return None

    incident_rows = query(get_user_connection, 
        f"""
        SELECT
          incident_id,
          opened_at,
          severity,
          incident_type,
          description,
          status
        FROM {SITE_INCIDENT_DETAIL_VIEW}
        WHERE site_id = ?
        ORDER BY
          CASE severity
            WHEN 'Critical' THEN 1
            WHEN 'High' THEN 2
            WHEN 'Medium' THEN 3
            ELSE 4
          END,
          opened_at DESC
        """,
        (site_id,),
    )

    maintenance_rows = query(get_user_connection, 
        f"""
        SELECT
          event_id,
          scheduled_start,
          scheduled_end,
          maintenance_type,
          assigned_team,
          status
        FROM {SITE_MAINTENANCE_DETAIL_VIEW}
        WHERE site_id = ?
        ORDER BY scheduled_start ASC
        """,
        (site_id,),
    )

    return {
        "site": site_rows[0],
        "incidents": incident_rows,
        "maintenance": maintenance_rows,
    }


@app.route("/api/sites/<site_id>/details")
def get_site_details(site_id):
    logger.info("site detail bundle requested site_id=%s", site_id)

    details = fetch_site_details(site_id)

    if not details:
        return jsonify({"error": "Site not found"}), 404

    return jsonify(details)

@app.post("/api/sites/<site_id>/briefing")
def get_site_briefing(site_id):
    """Generate an operational briefing — mixed authorization in one request.

    This endpoint uses three operations with two different identities:

      1. Fetch site data        → user identity (business data; row filters apply)
      2. Call the LLM           → app identity  (stateless model; prompt in, text out)
      3. Write an audit record  → app identity  (must succeed regardless of user grants)
    """
    logger.info("site briefing requested site_id=%s", site_id)

    if not MODEL_SERVICE_NAME:
        logger.warning("briefing rejected: MODEL_SERVICE_NAME not configured")
        return jsonify({"error": "Model service is not configured."}), 500

    # --- Step 1: Fetch data as the user -----------------------------------
    # The user's Unity Catalog grants determine what data reaches the prompt.
    # If the user cannot see this site, they get a 404 — not someone else's data.
    details = fetch_site_details(site_id)

    if not details:
        return jsonify({"error": "Site not found"}), 404

    # --- Step 2: Call the LLM as the app ----------------------------------
    # The prompt never contains data that wasn't already scoped by the user's
    # grants in step 1, and the response flows back to the same user; so no user
    # boundary is crossed. The model endpoint itself is a stateless text
    # processor: it doesn't query Unity Catalog or access any data store.
    # The identity question here is about endpoint access, not data safety,
    # and the app provides the model as a feature to all its users.
    # If per-user endpoint access control were needed, use OBO instead.
    prompt = f"""
Use the JSON payload below to produce a compact operational briefing for a narrow application side panel.

Do NOT simply restate every field. Focus only on what matters, why it matters, and what the operator should do next. Write in this exact format:

Assessment: One sentence, maximum 25 words.
Key concerns: maximum 3 bullets, 15 words each.
Recommended actions: maximum 3 bullets, 15 words each.

Rules:
- Use only the JSON payload.
- Do not invent facts.
- Avoid markdown tables.
- Avoid headings other than the exact labels above.

JSON payload:
{json.dumps(details, default=str, indent=2)}
"""

    try:
        briefing = query_llm(prompt)
    except Exception as e:
        logger.error("briefing generation failed site_id=%s error=%r", site_id, e)
        return jsonify({"error": "Could not generate operational briefing."}), 500

    # --- Step 3: Write an audit record as the app -------------------------
    # The service principal writes to the audit table because:
    #   - Users should not need INSERT grants on the audit table.
    #   - The audit write must succeed even if the user's query partially failed.
    #   - Users must not be able to tamper with audit records.
    try:
        user_email = request.headers.get("x-forwarded-email", "unknown")
        query(get_app_connection, 
            f"""
            INSERT INTO {AUDIT_LOG_TABLE}
            (requested_at, user_email, site_id, action)
            VALUES (CURRENT_TIMESTAMP(), ?, ?, 'briefing')
            """,
            (user_email, site_id),
        )
    except Exception as e:
        # Audit failure is logged but never blocks the user's response.
        logger.warning("audit write failed site_id=%s error=%r", site_id, e)

    return jsonify({
        "briefing": briefing,
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("DATABRICKS_APP_PORT", "8000")))