# Banking Web Application — Implementation Task Plan

> Reference documents: `IMPLEMENTATION_PLAN.md`, `STEP_BY_STEP_IMPLEMENTATION_GUIDE.md`
> Build order follows the guide's five phases: Foundation → Auth → Dashboard → Transactions → Polish

---

## Top-Level Overview

Build a full-stack banking web application using:
- **Frontend:** HTML + Bootstrap (Jinja2 templates) in `FRONTEND/`
- **Backend:** Python Flask in `BACKEND/`
- **Database:** SQLite (`BACKEND/bank.db`)

Features: Customer Login, Dashboard (balance display), Deposit, Withdraw, Logout.

Each sub-task is self-contained and ordered so that each depends only on previously completed tasks.

---

## Sub-Task 1 — Project Scaffold & Configuration

**Intent:** Create all folders, the Flask config file, and the `requirements.txt` so every subsequent task has a place to land.

**Expected Outcomes:**
- Folder tree `FRONTEND/templates/`, `FRONTEND/static/`, `BACKEND/` exists.
- `BACKEND/config.py` contains `SECRET_KEY`, `DATABASE`, and `DEBUG` settings.
- `requirements.txt` at project root lists `flask` and `pytest`.
- `.gitignore` excludes `venv/`, `*.db`, `.env`, `__pycache__/`.

**Todo List:**
1. Create `FRONTEND/templates/` and `FRONTEND/static/` directories (add `.gitkeep` placeholders).
2. Create `BACKEND/config.py` with `SECRET_KEY`, `DATABASE` (path to `BACKEND/bank.db`), `DEBUG=True`, `TESTING=False`.
3. Create `requirements.txt` at project root with `flask` and `pytest`.
4. Create `.gitignore` at project root.

**Relevant Context:** Guide §1.2, §1.5, §2.1

**Status:** [ ] pending

---

## Sub-Task 2 — Database Layer (`models.py`)

**Intent:** Create the SQLite schema, seed one test customer, and provide all data-access functions so routes never write raw SQL.

**Expected Outcomes:**
- `BACKEND/models.py` exists with `init_db()`, `get_customer_by_username()`, `get_customer_by_id()`, `update_balance()`, `record_transaction()`.
- Calling `init_db()` creates `customers` and `transactions` tables (idempotent).
- One seeded customer (`alice` / password `password123`) with balance `$1,000.00`.
- Rows are returned as `sqlite3.Row` objects (name-accessible).

**Todo List:**
1. Write `get_db_connection()` helper — opens connection to `DATABASE` from config, sets `row_factory = sqlite3.Row`.
2. Write `init_db()` — creates both tables with `IF NOT EXISTS`; seeds one customer (hashed password) only when the table is empty.
3. Write `get_customer_by_username(username)` — SELECT by username, return single row or None.
4. Write `get_customer_by_id(customer_id)` — SELECT by id, return single row or None.
5. Write `update_balance(customer_id, new_balance)` — UPDATE customers SET balance.
6. Write `record_transaction(customer_id, tx_type, amount)` — INSERT into transactions with current UTC timestamp.

**Relevant Context:** Guide §2.2, §2.3; Plan §5.3 Account Management

**Status:** [ ] pending

---

## Sub-Task 3 — Authentication Helpers (`auth.py`)

**Intent:** Provide password hashing/verification and the `login_required` decorator used by all protected routes.

**Expected Outcomes:**
- `BACKEND/auth.py` exists with `hash_password()`, `verify_password()`, and `login_required` decorator.
- The decorator redirects unauthenticated requests to `/login`.
- Passwords are never stored or compared as plain text.

**Todo List:**
1. Write `hash_password(plain)` — wraps `werkzeug.security.generate_password_hash`.
2. Write `verify_password(plain, hashed)` — wraps `werkzeug.security.check_password_hash`, returns bool.
3. Write `login_required(f)` decorator — checks `session.get('customer_id')`; if absent redirects to `url_for('login')`; uses `functools.wraps`.

**Relevant Context:** Guide §2.4; Plan §5.1 Authentication Module

**Status:** [ ] pending

---

## Sub-Task 4 — Flask Application & Routes (`app.py`)

**Intent:** Wire config, models, and auth into a running Flask app with all five routes correctly implemented.

**Expected Outcomes:**
- `BACKEND/app.py` creates a Flask app with `template_folder` and `static_folder` pointing to `FRONTEND/`.
- Loads config from `config.py`.
- Calls `init_db()` before first request (using `with app.app_context()`).
- Five routes work: `GET/POST /login`, `GET /dashboard`, `POST /deposit`, `POST /withdraw`, `GET /logout`.
- Custom error handlers for 404 and 500.
- Post-Redirect-Get pattern applied to all POST routes.
- `app.run()` guard at the bottom.

**Todo List:**
1. Create Flask app object, set `template_folder='../FRONTEND/templates'`, `static_folder='../FRONTEND/static'`.
2. Load `SECRET_KEY` and `DEBUG` from `config.py` into `app.config`.
3. Call `init_db()` inside an `app.app_context()` block at module load time.
4. Implement `GET /login` — redirect to dashboard if already logged in, else render `login.html`.
5. Implement `POST /login` — validate fields present → lookup customer → verify password → set session → redirect dashboard; on failure flash generic error and redirect to `GET /login`.
6. Implement `GET /dashboard` (login_required) — fetch customer by session id → render `dashboard.html` with customer data.
7. Implement `POST /deposit` (login_required) — parse + validate amount → update balance → record transaction → flash success → redirect dashboard.
8. Implement `POST /withdraw` (login_required) — parse + validate amount → check sufficient funds → update balance → record transaction → flash success → redirect dashboard.
9. Implement `GET /logout` — `session.clear()` → flash logout message → redirect login.
10. Register `@app.errorhandler(404)` and `@app.errorhandler(500)` handlers.

**Relevant Context:** Guide §2.5, §2.6, §2.7; Plan §5.1–5.4

**Status:** [ ] pending

---

## Sub-Task 5 — Base HTML Template (`base.html`)

**Intent:** Create the shared page skeleton with Bootstrap CDN, navbar, and flash message block that all other templates extend.

**Expected Outcomes:**
- `FRONTEND/templates/base.html` exists.
- Links Bootstrap 5 CSS and JS from CDN.
- Navbar shows app name; shows "Logout" link only when `session.customer_id` is set.
- Flash message block renders success (green) and error (red) dismissible Bootstrap alerts.
- Defines a `{% block content %}{% endblock %}` for child templates.

**Todo List:**
1. Write the full HTML5 document shell with `<head>` metadata, Bootstrap 5 CDN stylesheet link, and `style.css` link.
2. Write the Bootstrap `navbar` with brand name and conditional Logout link.
3. Write the flash messages loop using `get_flashed_messages(with_categories=true)`, mapping category to Bootstrap alert class.
4. Add `{% block content %}{% endblock %}` in the `<main>` area.
5. Add Bootstrap JS bundle CDN link before `</body>`.

**Relevant Context:** Guide §3.1, §3.5

**Status:** [ ] pending

---

## Sub-Task 6 — Login Page (`login.html`)

**Intent:** Render the customer login form with proper Bootstrap styling, validation attributes, and form submission to `POST /login`.

**Expected Outcomes:**
- `FRONTEND/templates/login.html` exists and extends `base.html`.
- Centred Bootstrap card with username and password inputs.
- Both inputs have `required`; username has `autofocus`.
- Form `action` uses `url_for('login')`, `method="post"`.
- Flash errors from the backend display via the inherited flash block.

**Todo List:**
1. Extend `base.html`, set page title block to "Login".
2. Wrap content in a `container` with centred `row`/`col` grid.
3. Create Bootstrap `card` with heading "Customer Login".
4. Add `form` with correct `action` and `method`.
5. Add `form-control` username input (name=`username`, required, autofocus).
6. Add `form-control` password input (name=`password`, required).
7. Add `btn btn-primary` submit button labelled "Login".

**Relevant Context:** Guide §3.2; Plan §5.1

**Status:** [ ] pending

---

## Sub-Task 7 — Dashboard Page (`dashboard.html`)

**Intent:** Render the authenticated customer's account summary with balance display, deposit form, and withdrawal form.

**Expected Outcomes:**
- `FRONTEND/templates/dashboard.html` exists and extends `base.html`.
- Displays welcome message with customer's full name.
- Displays current balance formatted as USD currency.
- Deposit form: numeric input + green submit button → `POST /deposit`.
- Withdraw form: numeric input + red submit button → `POST /withdraw`.
- Both forms side-by-side on desktop (Bootstrap grid `col-md-6`), stacked on mobile.
- Inputs use `type="number"`, `min="0.01"`, `step="0.01"`, `required`.

**Todo List:**
1. Extend `base.html`, set page title block to "Dashboard".
2. Add welcome heading using `{{ customer['full_name'] }}` template variable.
3. Add balance card using `{{ "%.2f"|format(customer['balance']) }}` formatted display.
4. Build two-column Bootstrap grid row.
5. Left column: deposit card with form (action=`url_for('deposit')`, method=`post`), amount input, green submit.
6. Right column: withdraw card with form (action=`url_for('withdraw')`, method=`post`), amount input, red/warning submit.

**Relevant Context:** Guide §3.3, §3.4; Plan §5.2 Dashboard

**Status:** [ ] pending

---

## Sub-Task 8 — Custom CSS (`style.css`)

**Intent:** Add minimal custom styles on top of Bootstrap for balance figure prominence and banking brand feel.

**Expected Outcomes:**
- `FRONTEND/static/style.css` exists.
- Balance figure is styled with a larger font size and distinct colour.
- No layout overrides that break Bootstrap's grid.

**Todo List:**
1. Create `style.css` with a rule targeting the balance display element (by CSS class).
2. Add a rule for the navbar brand (optional accent colour).
3. Keep the file under 30 lines — Bootstrap handles everything else.

**Relevant Context:** Guide §3.5

**Status:** [ ] pending

---

## Sub-Task 9 — Error Pages (404 & 500)

**Intent:** Provide user-friendly error pages that extend `base.html` so the navbar and styles are consistent.

**Expected Outcomes:**
- `FRONTEND/templates/404.html` and `FRONTEND/templates/500.html` exist.
- Both extend `base.html` and display a clear, friendly message.
- `app.py` error handlers render these templates with the correct HTTP status code.

**Todo List:**
1. Create `404.html` extending `base.html` with "Page Not Found" heading and link back to `/dashboard`.
2. Create `500.html` extending `base.html` with "Something went wrong" message.
3. Confirm `app.py` error handlers pass these template names.

**Relevant Context:** Guide §2.7

**Status:** [ ] pending

---

## Sub-Task 10 — Tests (`tests/`)

**Intent:** Cover authentication helpers with unit tests and all five routes with integration tests using Flask's test client and an in-memory SQLite database.

**Expected Outcomes:**
- `tests/test_auth.py` unit tests pass for `hash_password` and `verify_password`.
- `tests/test_routes.py` integration tests pass for all route scenarios listed in Guide §6.2.
- Tests use an in-memory database (`":memory:"`) and never touch `bank.db`.
- Running `pytest` from the project root finds and passes all tests.

**Todo List:**
1. Create `tests/__init__.py` (empty).
2. Create `tests/conftest.py` — a pytest fixture that overrides `DATABASE` config to `":memory:"`, calls `init_db()`, and yields a Flask test client.
3. Write `tests/test_auth.py` — unit tests for `hash_password` and `verify_password` with valid and invalid inputs.
4. Write `tests/test_routes.py` — integration tests covering: login success, login failure, dashboard without session (→ redirect), dashboard with session (→ 200), deposit valid, deposit invalid (zero/negative), withdraw valid, withdraw over-balance, logout.

**Relevant Context:** Guide §6.1, §6.2; Plan §Phase 5

**Status:** [ ] pending

---

## Sub-Task 11 — README & Final Validation

**Intent:** Provide clear startup instructions for any developer, and confirm the application runs end-to-end.

**Expected Outcomes:**
- `README.md` at project root with setup, run instructions, and test credentials.
- `flask run` from `BACKEND/` (with `FLASK_APP=app.py`) starts the server successfully.
- Navigating to `http://127.0.0.1:5000` redirects to `/login`.
- Login with `alice` / `password123` works and lands on the dashboard.
- All `pytest` tests pass with no failures.

**Todo List:**
1. Write `README.md` — prerequisites, clone/setup steps, virtual-env activation, `pip install -r requirements.txt`, how to run, test credentials, how to run tests.
2. Do a final end-to-end manual check: login → deposit → withdraw → logout → unauthenticated access blocked.

**Relevant Context:** Guide §7.1, §7.4

**Status:** [ ] pending

---

*Implementation follows the sequence above. Each sub-task updates its Status from `[ ] pending` to `[x] done` when complete.*
