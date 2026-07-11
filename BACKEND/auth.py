import functools
from flask import session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(plain: str) -> str:
    """Return a salted hash of *plain* using werkzeug's PBKDF2-HMAC-SHA256."""
    return generate_password_hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Return True if *plain* matches *hashed*, False otherwise.

    Comparison is done by werkzeug — plain text is never stored or logged.
    """
    return check_password_hash(hashed, plain)


def login_required(f):
    """Route decorator — redirects unauthenticated requests to the login page.

    Usage::

        @app.route('/dashboard')
        @login_required
        def dashboard():
            ...
    """
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("customer_id"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function
