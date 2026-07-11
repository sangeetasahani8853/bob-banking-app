import sqlite3
import os
import sys

# Allow imports from BACKEND/ regardless of working directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

# ---------------------------------------------------------------------------
# Connection helper
# ---------------------------------------------------------------------------
# When DATABASE is ':memory:' (test mode) we keep a single persistent
# connection on config._test_conn so that all calls in a test share the
# same in-memory database.  For normal file-based databases a fresh
# connection is opened and closed on every call.

def get_db_connection():
    """Open and return a connection to the SQLite database.

    The row_factory is set to sqlite3.Row so that columns can be accessed
    by name (row['balance']) rather than by index (row[2]).

    In test mode (DATABASE == ':memory:') a single shared connection is
    reused so that all callers see the same in-memory database.
    """
    if config.DATABASE == ":memory:":
        # Reuse or create the single shared in-memory connection
        if not getattr(config, "_test_conn", None):
            conn = sqlite3.connect(":memory:", check_same_thread=False)
            conn.row_factory = sqlite3.Row
            config._test_conn = conn
        else:
            config._test_conn.row_factory = sqlite3.Row
        return _NonClosingConnection(config._test_conn)

    conn = sqlite3.connect(config.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


class _NonClosingConnection:
    """Thin wrapper that makes close() a no-op for the shared test connection."""

    def __init__(self, conn):
        self._conn = conn

    def cursor(self, *args, **kwargs):
        return self._conn.cursor(*args, **kwargs)

    def execute(self, *args, **kwargs):
        return self._conn.execute(*args, **kwargs)

    def executemany(self, *args, **kwargs):
        return self._conn.executemany(*args, **kwargs)

    def commit(self):
        self._conn.commit()

    def close(self):
        pass  # intentionally do nothing — the connection must stay alive

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


def init_db():
    """Create the database tables if they do not already exist, then seed
    one test customer when the customers table is empty.

    This function is idempotent — calling it multiple times is safe.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # --- Create customers table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL,
            full_name TEXT   NOT NULL,
            balance  REAL    NOT NULL DEFAULT 0.0
        )
    """)

    # --- Create transactions table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            tx_type     TEXT    NOT NULL,
            amount      REAL    NOT NULL,
            created_at  TEXT    NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers (id)
        )
    """)

    # --- Seed a test customer only when the table is empty ---
    row = cursor.execute("SELECT COUNT(*) FROM customers").fetchone()
    if row[0] == 0:
        # Import here to avoid a circular import at module load time
        from auth import hash_password

        seed_customers = [
            ("alice", hash_password("password123"), "Alice Johnson", 1000.00),
            ("bob",   hash_password("password456"), "Bob Williams",  2500.00),
        ]
        cursor.executemany(
            "INSERT INTO customers (username, password, full_name, balance) VALUES (?, ?, ?, ?)",
            seed_customers,
        )

    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Data-access functions — one per operation, no raw SQL in route handlers
# ---------------------------------------------------------------------------

def get_customer_by_username(username: str):
    """Return the customer row matching *username*, or None if not found."""
    conn = get_db_connection()
    customer = conn.execute(
        "SELECT * FROM customers WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return customer


def get_customer_by_id(customer_id: int):
    """Return the customer row for *customer_id*, or None if not found."""
    conn = get_db_connection()
    customer = conn.execute(
        "SELECT * FROM customers WHERE id = ?", (customer_id,)
    ).fetchone()
    conn.close()
    return customer


def update_balance(customer_id: int, new_balance: float):
    """Overwrite the stored balance for *customer_id* with *new_balance*."""
    conn = get_db_connection()
    conn.execute(
        "UPDATE customers SET balance = ? WHERE id = ?",
        (round(new_balance, 2), customer_id),
    )
    conn.commit()
    conn.close()


def record_transaction(customer_id: int, tx_type: str, amount: float):
    """Insert a transaction record for *customer_id*.

    *tx_type* should be either 'deposit' or 'withdrawal'.
    The timestamp is stored as an ISO-8601 UTC string.
    """
    from datetime import datetime, timezone

    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO transactions (customer_id, tx_type, amount, created_at) VALUES (?, ?, ?, ?)",
        (customer_id, tx_type, round(amount, 2), created_at),
    )
    conn.commit()
    conn.close()
