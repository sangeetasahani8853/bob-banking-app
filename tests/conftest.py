"""
pytest configuration and shared fixtures.

Key design decisions:
- All tests use an in-memory SQLite database (':memory:') so the real
  bank.db is never touched.
- In-memory mode uses a single persistent connection (config._test_conn)
  so init_db(), routes, and model functions all see the same database.
- The shared connection is reset before each test so every test starts
  with a clean, freshly seeded database.
- config.DATABASE is set to ':memory:' before the Flask app module is
  (re)imported, which prevents app.py's before_request from writing to
  a real file.
"""

import os
import sys
import importlib
import pytest

# Make BACKEND importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "BACKEND"))

import config   # noqa: E402
import models   # noqa: E402


def _reset_test_db():
    """Discard the shared in-memory connection so the next call to
    get_db_connection() creates a fresh, empty database."""
    conn = getattr(config, "_test_conn", None)
    if conn is not None:
        try:
            conn.close()
        except Exception:
            pass
        config._test_conn = None


@pytest.fixture
def app():
    """Flask app configured for testing with a fresh in-memory database."""
    # 1. Reset any leftover in-memory connection from a previous test
    _reset_test_db()

    # 2. Point DATABASE at ':memory:' BEFORE importing/reloading app.py
    config.DATABASE = ":memory:"
    config.TESTING = True
    config.DEBUG = False

    # 3. Reload app module so it picks up the new config values and its
    #    _db_initialised flag is reset to False
    import app as app_module
    importlib.reload(app_module)
    flask_app = app_module.app

    flask_app.config["TESTING"] = True
    flask_app.config["SECRET_KEY"] = "test-secret-key"

    yield flask_app

    # Teardown
    _reset_test_db()


@pytest.fixture
def client(app):
    """Flask test client backed by the in-memory database."""
    return app.test_client()


@pytest.fixture
def logged_in_client(client):
    """Test client pre-authenticated as 'alice'."""
    client.post(
        "/login",
        data={"username": "alice", "password": "password123"},
        follow_redirects=False,
    )
    return client
