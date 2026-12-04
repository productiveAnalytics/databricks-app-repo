from databricks.sdk import WorkspaceClient
import os
import sys
import requests

workspace = WorkspaceClient()

# handle the common pattern of retrieving an environment variable (with optional default)
# and properly erroring out if it isn't set
def get_envar(name, default=None):
    value = os.getenv(name, default)
    if not value:
        print(f"Fatal error: Required environment variable '{name}' is not set.", file=sys.stderr)
        sys.exit(1)

    return value

# get Data API base URL from environment (threaded in via app YAML)
# TODO

# read schema from PGSCHEMA
# TODO

def get_auth_headers():
    """Fetch a fresh Lakebase token and return headers for Data API requests."""
    return {
        "Authorization": f"Bearer {workspace.config.oauth_token().access_token}",
        "Content-Type": "application/json"
    }

# column definitions for reference (table must already exist)
CUSTOMER_FIELDS = [
    "first_name", "last_name", "email", "phone_number",
    "company", "industry", "state", "lead_quality",
    "notes", "submitted_date"
]

def append_record(row: list, fieldnames: list[str], client: str = None) -> None:
    # validate field names against known columns
    invalid = set(fieldnames) - set(CUSTOMER_FIELDS)
    if invalid:
        raise ValueError(f"Invalid fields: {invalid}")

    # build JSON payload from fieldnames and values
    payload = dict(zip(fieldnames, row))

    # response = TODO
    # response.raise_for_status()
