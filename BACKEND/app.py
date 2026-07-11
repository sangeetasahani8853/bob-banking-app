import os
import sys

# Ensure BACKEND/ is on the path so config, models, auth can be imported
# regardless of which directory the app is launched from.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
)

import config
from models import (
    init_db,
    get_customer_by_username,
    get_customer_by_id,
    update_balance,
    record_transaction,
)
from auth import verify_password, login_required

# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------

# Resolve paths relative to this file so the app works regardless of the
# current working directory.
_backend_dir = os.path.dirname(os.path.abspath(__file__))
_frontend_dir = os.path.join(_backend_dir, "..", "FRONTEND")

app = Flask(
    __name__,
    template_folder=os.path.join(_frontend_dir, "templates"),
    static_folder=os.path.join(_frontend_dir, "static"),
)

# Load settings from config.py
app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["DEBUG"] = config.DEBUG
app.config["TESTING"] = config.TESTING

# Initialise the database lazily on first request so that tests can
# override config.DATABASE before the module-level init_db() call runs.
_db_initialised = False


@app.before_request
def _ensure_db():
    global _db_initialised
    if not _db_initialised:
        init_db()
        _db_initialised = True


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Redirect root URL to the dashboard (or login if not authenticated)."""
    return redirect(url_for("dashboard"))


# --- Route 1: Login ---

@app.route("/login", methods=["GET", "POST"])
def login():
    """GET  — render the login form (redirect to dashboard if already logged in).
    POST — validate credentials and create a session on success.
    """
    # Already authenticated — skip the login page
    if session.get("customer_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # Server-side presence check (supplements HTML `required`)
        if not username or not password:
            flash("Please enter both username and password.", "danger")
            return redirect(url_for("login"))

        customer = get_customer_by_username(username)

        # Always show the same generic message — do not reveal which field failed
        if customer is None or not verify_password(password, customer["password"]):
            flash("Invalid username or password.", "danger")
            return redirect(url_for("login"))

        # Credentials are valid — create the session
        session["customer_id"] = customer["id"]
        flash(f"Welcome back, {customer['full_name']}!", "success")
        return redirect(url_for("dashboard"))

    # GET — render the login form
    return render_template("login.html")


# --- Route 2: Dashboard ---

@app.route("/dashboard")
@login_required
def dashboard():
    """Display the authenticated customer's account summary."""
    customer = get_customer_by_id(session["customer_id"])
    return render_template("dashboard.html", customer=customer)


# --- Route 3: Deposit ---

@app.route("/deposit", methods=["POST"])
@login_required
def deposit():
    """Validate and apply a deposit to the customer's account."""
    raw_amount = request.form.get("amount", "").strip()

    # --- Validation ---
    amount = _parse_positive_amount(raw_amount)
    if amount is None:
        flash("Deposit amount must be a positive number.", "danger")
        return redirect(url_for("dashboard"))

    # --- Apply ---
    customer = get_customer_by_id(session["customer_id"])
    new_balance = round(customer["balance"] + amount, 2)
    update_balance(customer["id"], new_balance)
    record_transaction(customer["id"], "deposit", amount)

    flash(f"Deposit of ${amount:,.2f} was successful. New balance: ${new_balance:,.2f}.", "success")
    return redirect(url_for("dashboard"))


# --- Route 4: Withdraw ---

@app.route("/withdraw", methods=["POST"])
@login_required
def withdraw():
    """Validate and apply a withdrawal from the customer's account."""
    raw_amount = request.form.get("amount", "").strip()

    # --- Explicit validation checks ---
    if not raw_amount:
        flash("Amount is required", "danger")
        return redirect(url_for("dashboard"))

    try:
        _amount_check = float(raw_amount)
    except (ValueError, TypeError):
        _amount_check = 0
    if _amount_check <= 0:
        flash("Amount must be greater than zero", "danger")
        return redirect(url_for("dashboard"))

    _current_customer = get_customer_by_id(session["customer_id"])
    if _amount_check > _current_customer["balance"]:
        flash("Insufficient funds", "danger")
        return redirect(url_for("dashboard"))

    # --- Validation ---
    amount = _parse_positive_amount(raw_amount)
    if amount is None:
        flash("Withdrawal amount must be a positive number.", "danger")
        return redirect(url_for("dashboard"))

    customer = get_customer_by_id(session["customer_id"])

    # Insufficient funds check — never let the balance go negative
    if amount > customer["balance"]:
        flash(
            f"Insufficient funds. Your current balance is ${customer['balance']:,.2f}.",
            "danger",
        )
        return redirect(url_for("dashboard"))

    # --- Apply ---
    new_balance = round(customer["balance"] - amount, 2)
    update_balance(customer["id"], new_balance)
    record_transaction(customer["id"], "withdrawal", amount)

    flash(f"Withdrawal of ${amount:,.2f} was successful. New balance: ${new_balance:,.2f}.", "success")
    return redirect(url_for("dashboard"))


# --- Route 5: Logout ---

@app.route("/logout")
def logout():
    """Clear the session and redirect to the login page."""
    session.clear()
    flash("You have been logged out successfully.", "success")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template("500.html"), 500


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_positive_amount(value: str):
    """Parse *value* as a float with at most 2 decimal places.

    Returns the parsed amount (rounded to 2dp) if it is a positive number,
    or None if the input is invalid, zero, or negative.
    """
    try:
        amount = round(float(value), 2)
    except (ValueError, TypeError):
        return None

    if amount <= 0:
        return None

    return amount


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=config.DEBUG)
