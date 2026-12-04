from databricks.sdk import WorkspaceClient
import uuid
import os
import psycopg
from psycopg import sql
from psycopg_pool import ConnectionPool
import sys

workspace = WorkspaceClient()

# handle the common pattern of retrieving an environment variable (with optional default)
# and properly erroring out if it isn't set
def get_envar(name, default=None):
    value = os.getenv(name, default)
    if not value:
        print(f"Fatal error: Required environment variable '{name}' is not set.", file=sys.stderr)
        sys.exit(1)

    return value

# get compute from environment
lakebase_compute = get_envar("APP_LAKEBASE")

# get host from environment or fallback to using API
host = get_envar(
    "PGHOST",
    default=workspace.postgres.get_endpoint(name=lakebase_compute).status.hosts.host
)

# get database from environment
database = get_envar(
    "PGDATABASE",
    default='databricks_postgres'
)

# get user from environment or fallback to currently connected user
username = get_envar(
    "PGUSER",
    default=workspace.current_user.me().user_name
)

# determine schema
# read PGSCHEMA, default to public
schema = get_envar(
    "PGSCHEMA",
    default="public"
)

# define a Lakebase-specific psycopg connection handler that uses the generate_database_credential()
# API to obtain a fresh token to pass up the chain
class LakebaseConnection(psycopg.Connection):

    @classmethod
    def connect(
        cls,
        conninfo: str="",
        *,
        workspace=None,
        endpoint=None,
        **kwargs
    ):
        # fetch new Lakebase token
        cred = workspace.postgres.generate_database_credential(endpoint=endpoint)

        # inject token into the connect() call
        kwargs["password"] = cred.token
        conn = super().connect(conninfo, **kwargs)

        return conn
    
# initialize connection pool using the Lakebase connection handler
pool = ConnectionPool(
    conninfo=f"dbname={database} user={username} host={host}",
    connection_class=LakebaseConnection,
    kwargs= {
        # pass workspace connection and Lakebase compute to the connect() method
        "workspace": workspace,
        "endpoint": lakebase_compute
    },
    min_size=1,
    max_size=10,
    open=True
)

# abstract PostGreSQL table DDL and DML
class Table:
    def __init__(self, table_name, columns, schema_name='public'):
        self.schema_name = schema_name
        self.table_name = table_name

        # accept a list of tuples (name, dbtye) or a dict (which will get converted to the tuple representation)
        self.columns = list(columns.items()) if isinstance(columns, dict) else columns

        # build a list of just the column names for quicker validation
        self.column_names = {name for name, _ in self.columns}

    # get fully qualified table reference (schema.table) in the form of a SQL object
    @property
    def fully_qualified_table(self):
        return sql.SQL("{}.{}").format(
            sql.Identifier(self.schema_name),
            sql.Identifier(self.table_name)
        )

    # generate safe DDL for creating the schema
    def create_schema_ddl(self):
        return sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(
            sql.Identifier(self.schema_name)
        )

    # generate safe DDL for creating the table
    def create_table_ddl(self):
        col_defs = [
            sql.SQL("{} {}").format(sql.Identifier(name), sql.SQL(dbtype))
            for name, dbtype in self.columns
        ]

        return sql.SQL("CREATE TABLE IF NOT EXISTS {} ({})").format(
            self.fully_qualified_table,
            sql.SQL(", ").join(col_defs)
        )
        
    # validate that all specified fields are valid table columns
    def validate_fields(self, fields):
        invalid = set(fields) - self.column_names
        if invalid:
            raise ValueError(f"Invalid fields: {invalid}")

    # generate safe DML for inserting a record
    def insert_dml(self, fieldnames):
        # ensure all fields belong to the table
        self.validate_fields(fieldnames)

        # generate the SQL fragment consisting of the list of column names
        column_identifiers = sql.SQL(", ").join(
            [
                sql.Identifier(f) for f in fieldnames
            ]
        )

        # generate the SQL fragment consisting of the list of placeholders for the input values
        placeholders = sql.SQL(", ").join(
            [
                sql.Placeholder(f) for f in fieldnames
            ]
        )

        # build into a full SQL statement
        return sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
            self.fully_qualified_table,
            column_identifiers,
            placeholders
        )

    # convenience function to execute commands to create schema and table
    def initialize(self, conn):
        with conn.cursor() as cur:
            cur.execute(
                sql.SQL("{}; {}").format(
                    self.create_schema_ddl(),
                    self.create_table_ddl()
                )
            )

    # generate a dict mapping field names to values
    def map_values(self, fieldnames, values):
        if len(fieldnames) != len(values):
            raise ValueError("Fieldnames and values must have same length")
        return dict(zip(fieldnames, values))
    
customers = Table(
    "customers",
    {
        'id': 'BIGINT GENERATED ALWAYS AS IDENTITY',
        'first_name': 'TEXT',
        'last_name': 'TEXT',
        'email': 'TEXT',
        'phone_number': 'TEXT',
        'company': 'TEXT',
        'industry': 'TEXT',
        'state': 'TEXT',
        'lead_quality': 'TEXT',
        'notes': 'TEXT',
        'submitted_date': 'TIMESTAMP'
    },
    schema_name=schema
)

# init customer table if it doesn't exist
with pool.connection() as conn:
    customers.initialize(conn)
    conn.commit()

def append_record(row: list, fieldnames: list[str], client: str = None) -> None:

    with pool.connection() as conn:
        with conn.cursor() as cur:
            # safe insertion using user-supplied values (pass DML and values separately)
            cur.execute(
                customers.insert_dml(fieldnames),
                customers.map_values(fieldnames, row)
            )

            # unsafe insertion using flat formatted string
            # DO NOT USE IN PRODUCTION AS IT IS VULNERABLE TO SQL INJECTION ATTACKS
            # cur.execute(
            #     "INSERT INTO {0} ({1}) VALUES ({2})".format(                    
            #         f'"{customers.schema_name}"."{customers.table_name}"',
            #         ",".join(fieldnames),
            #         ",".join([f"'{r}'" for r in row])
            #     )
            # )

            conn.commit()

            print(f"Record {row} successfully inserted")