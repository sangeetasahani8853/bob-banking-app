# Banking Web Application — Step-by-Step Implementation Guide

> **How to use this document**
> This guide walks you through building the Banking Web Application described in
> [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) from scratch.
> Every section is written in plain English — it describes the **logic and intent**
> of what to build, not the exact code. Follow the sections in order; each phase
> depends on the previous one being complete.

---

## Table of Contents

1. [Environment Setup](#1-environment-setup)
2. [Backend Implementation](#2-backend-implementation)
3. [Frontend Implementation](#3-frontend-implementation)
4. [Integration Steps](#4-integration-steps)
5. [Validation Rules](#5-validation-rules)
6. [Testing](#6-testing)
7. [Deployment](#7-deployment)

---

## 1. Environment Setup

### 1.1 Prerequisites

Before writing a single line of code, confirm the following tools are available on your machine:

- **Python 3.8 or higher** — the runtime for the Flask backend. Verify by running `python --version` or `python3 --version` in your terminal. If it is not installed, download it from python.org and follow the installer instructions for your OS.
- **pip** — Python's package installer. It ships with Python 3.4+. Verify with `pip --version`.
- **A terminal / command prompt** — PowerShell on Windows, Terminal on macOS/Linux.
- **A code editor** — VS Code is recommended but any editor works.

---

### 1.2 Create the Project Folder Structure

Create the top-level project folder (`banking-workshop`) and inside it create two sub-folders: `FRONTEND` and `BACKEND`. Inside `FRONTEND`, create two more folders: `templates` and `static`. This mirrors the structure described in the implementation plan. At this stage all folders are empty — that is fine.

```
banking-workshop/
├── FRONTEND/
│   ├── templates/
│   └── static/
└── BACKEND/
```

---

### 1.3 Create and Activate a Virtual Environment

A virtual environment isolates this project's Python packages from the rest of your system, preventing version conflicts.

**Why this matters:** If you install Flask globally and later work on another Python project that needs a different version, the two will conflict. A virtual environment gives each project its own sandbox.

**Steps:**

1. Open a terminal and navigate (`cd`) into the `banking-workshop` root folder.
2. Ask Python to create a virtual environment folder — conventionally named `venv` — inside the project root. The virtual environment is just a folder containing a private copy of the Python interpreter and an isolated `site-packages` directory.
3. Activate the virtual environment. Once activated, any `pip install` commands will install packages only inside this environment, and the `python` command will point to the environment's interpreter, not the system one. Your terminal prompt will show the environment name as a prefix (e.g. `(venv)`) to confirm activation.
4. Always activate the virtual environment before running the application or installing packages.

---

### 1.4 Install Flask

With the virtual environment active, install Flask using pip. Flask is the only package that needs to be installed explicitly — it brings `werkzeug` (for password hashing and request utilities) and `jinja2` (for HTML templating) along with it automatically.

After installation, verify it worked by asking Python to import Flask without errors. If no error is shown, the installation was successful.

---

### 1.5 Create a `requirements.txt` File

Once Flask is installed, generate a `requirements.txt` file by asking pip to list all installed packages and their versions into that file. This file lives in the project root and allows anyone else (or a deployment server) to recreate the same environment in one command without manually installing each package.

---

### 1.6 Confirm Flask Is Runnable

Before building any features, confirm Flask can start. Create a minimal `app.py` inside the `BACKEND` folder — it should do nothing more than create a Flask application object and define a single test route that returns a plain "Hello" string. Then run `app.py` from the terminal. If Flask starts and you can open `http://127.0.0.1:5000` in a browser and see "Hello", your environment is correctly configured. Delete the test route afterwards.

---

## 2. Backend Implementation

Work through these sub-sections in order. Each file in `BACKEND/` has a single, clear responsibility.

---

### 2.1 Configuration (`config.py`)

**Purpose:** Centralise all settings in one place so the rest of the application never hard-codes values like file paths or secrets.

**What to put in it:**

- A `SECRET_KEY` — a long, random string that Flask uses to sign session cookies. Keep this value private; never commit a real secret to source control. For development, a simple hard-coded string is acceptable.
- The path to the SQLite database file — typically `BACKEND/bank.db` or a full absolute path constructed relative to the file's location.
- A `DEBUG` flag — set to `True` during development so Flask shows detailed error pages and auto-reloads when you change a file. This must be `False` in production.

**Logic note:** Other files will import these values rather than defining them locally. This makes it trivial to change a setting in one place and have it apply everywhere.

---

### 2.2 Database Initialisation (`models.py` — init section)

**Purpose:** Create the SQLite database and its tables the first time the application runs.

**What to build:**

Write a function — call it something like `init_db` — that connects to the SQLite file (creating it if it does not exist), then creates two tables if they do not already exist:

- A **customers table** that stores each customer's unique ID, username, hashed password, full name, and current balance.
- A **transactions table** that stores a record for every deposit and withdrawal — including which customer it belongs to, the transaction type, the amount, and the exact timestamp.

After creating the tables, the function should check whether any customer rows exist. If the database is empty (first run), insert one or two test customers with realistic names, usernames, and properly hashed passwords, and give them a starting balance. This seeding step means you have a working login to test with immediately.

Call `init_db` from `app.py` before the Flask development server starts. This ensures the database is always ready before any HTTP request arrives.

**Logic note:** Use `IF NOT EXISTS` in your table creation statements so the function can be called on every startup without destroying existing data.

---

### 2.3 Data-Access Layer (`models.py` — query functions)

**Purpose:** Wrap every SQL statement inside a named Python function so that route handlers never write raw SQL themselves.

**Functions to write:**

- `get_customer_by_username(username)` — look up a customer row by their username. Returns the full row (or nothing if not found). Used during login.
- `get_customer_by_id(customer_id)` — look up a customer by their numeric ID. Used on every page load to get the current balance and name.
- `update_balance(customer_id, new_balance)` — overwrite the stored balance for a given customer. Called after every transaction.
- `record_transaction(customer_id, transaction_type, amount)` — insert a new row into the transactions table. The timestamp should be set automatically at insert time.

**Logic note:** Each function should open a database connection, execute its query, commit any changes, close the connection, and return the result. Keeping connections short-lived (open → use → close) avoids holding locks on the SQLite file longer than necessary.

---

### 2.4 Authentication Helpers (`auth.py`)

**Purpose:** Provide the password-checking logic and a reusable session guard, keeping this cross-cutting concern out of the route definitions.

**What to build:**

**Password verification function:**
Accept a plain-text password (submitted from the login form) and a stored hash (retrieved from the database). Use `werkzeug.security.check_password_hash` to compare them. Return `True` if they match, `False` otherwise. Never compare passwords as plain strings.

**Password hashing function:**
Accept a plain-text password and return a hash using `werkzeug.security.generate_password_hash`. Use this when seeding test customers in `init_db`.

**Login-required decorator:**
Write a Python decorator that wraps any route function. When a request arrives at a protected route, the decorator checks whether the session contains a `customer_id` key. If yes, it allows the route function to run normally. If no, it immediately redirects the browser to `/login`. Apply this decorator to every route except `/login` and `/logout`.

**Logic note:** A decorator is just a function that wraps another function. Flask makes this pattern easy with `functools.wraps`. The goal is to write the session check once and reuse it everywhere, rather than copying the same `if 'customer_id' not in session` check into every route.

---

### 2.5 Flask Application & Routes (`app.py`)

**Purpose:** Wire everything together — create the Flask app, register routes, and call the appropriate model and auth functions.

Build the routes in this order:

---

#### Route 1 — Login (`GET /login` and `POST /login`)

**GET behaviour:** If the user is already logged in (session contains `customer_id`), redirect them straight to the dashboard — they do not need to see the login form again. Otherwise, render the login HTML template.

**POST behaviour:**
1. Read the username and password from the submitted form data.
2. Call `get_customer_by_username` to look up the customer.
3. If no customer is found, or if the password does not pass `verify_password`, flash an error message ("Invalid username or password") and re-render the login page. Do not reveal which field was wrong — giving separate "username not found" vs "wrong password" messages helps attackers enumerate valid usernames.
4. If credentials are valid, store the customer's numeric ID in the Flask session (`session['customer_id'] = customer.id`).
5. Redirect to `/dashboard`.

---

#### Route 2 — Dashboard (`GET /dashboard`)

Apply the login-required decorator.

1. Read the `customer_id` from the session.
2. Call `get_customer_by_id` to fetch the customer's current name and balance.
3. Pass that data to `dashboard.html` for rendering.
4. Any flash messages from previous requests (e.g. "Deposit successful") will be picked up and displayed by the template automatically.

---

#### Route 3 — Deposit (`POST /deposit`)

Apply the login-required decorator.

1. Read the submitted amount from the form.
2. Run validation (described in Section 5). If validation fails, flash an error and redirect back to the dashboard.
3. If valid, read the customer's current balance from the database.
4. Add the deposit amount to the current balance to produce the new balance.
5. Call `update_balance` to save the new balance.
6. Call `record_transaction` to log the deposit.
7. Flash a success message ("Deposit of $X successful") and redirect to `/dashboard`.

---

#### Route 4 — Withdraw (`POST /withdraw`)

Apply the login-required decorator.

1. Read the submitted amount from the form.
2. Run validation (described in Section 5). If validation fails, flash an error and redirect back to the dashboard.
3. Read the customer's current balance.
4. Check that the withdrawal amount does not exceed the balance. If it does, flash an "Insufficient funds" error and redirect to the dashboard without making any database changes.
5. If valid, subtract the amount from the balance to produce the new balance.
6. Call `update_balance` to save the new balance.
7. Call `record_transaction` to log the withdrawal.
8. Flash a success message and redirect to `/dashboard`.

---

#### Route 5 — Logout (`GET /logout`)

1. Call `session.clear()` to remove all session data, including the `customer_id`.
2. Flash a "You have been logged out" message (optional).
3. Redirect to `/login`.

**Logic note:** Always use `redirect` after a `POST` (the Post-Redirect-Get pattern). This prevents the browser from re-submitting the form if the user hits the back button or refreshes, which would cause accidental duplicate deposits or withdrawals.

---

### 2.6 Session Management

Flask's built-in session object is a signed, encrypted cookie stored in the browser. The `SECRET_KEY` in `config.py` is used to sign it — anyone who tampers with the cookie will invalidate the signature and Flask will reject it.

**Key rules to follow:**

- Store only the minimum necessary data in the session — just `customer_id` is enough. Do not store the balance, username, or any other customer data in the session; always re-fetch it from the database on each request. This ensures the displayed data is always current.
- Session data persists across requests until you call `session.clear()` or the cookie expires.
- Never store sensitive data (passwords, raw balances) in the session.

---

### 2.7 Error Handling

Register custom error handlers in `app.py` for the most common HTTP error codes:

- **404 Not Found** — the user navigated to a URL that does not exist. Render a friendly "Page not found" template rather than Flask's default error page.
- **403 Forbidden** — the user tried to access something they are not allowed to. Render a "Access denied" page.
- **500 Internal Server Error** — an unexpected exception occurred. Render a generic "Something went wrong" page that does not expose stack traces or internal details to the user.

**Logic note:** In development, Flask's `DEBUG=True` mode will show you detailed stack traces in the browser. In production, those traces must be hidden from users and logged server-side instead.

---

## 3. Frontend Implementation

All HTML files live in `FRONTEND/templates/`. Flask's Jinja2 engine renders them on the server and sends finished HTML to the browser. Custom CSS lives in `FRONTEND/static/style.css`.

---

### 3.1 Base Layout Template (`base.html`)

**Purpose:** Define the shared page skeleton that all other templates extend, so you do not repeat the Bootstrap CDN link, the navigation bar, or the flash message block on every page.

**What to include:**

- The standard HTML document structure (`<!DOCTYPE html>`, `<head>`, `<body>`).
- Inside `<head>`: the Bootstrap CSS CDN link, the page title (using a Jinja2 block so child templates can override it), and a link to `style.css`.
- A navigation bar across the top using Bootstrap's `navbar` component. The navbar should show the application name ("SecureBank" or similar) on the left. On the right, show a "Logout" link — but only when the user is logged in. You can detect this in the template by checking whether `session.customer_id` exists.
- A **flash message block** — loop through Flask's `get_flashed_messages` with categories. Display each message in a Bootstrap alert box. Use green (`alert-success`) for success messages and red (`alert-danger`) for errors. Include a close button. This block will appear on every page that extends `base.html` without any additional work in child templates.
- A `content` block that child templates fill in with their page-specific HTML.
- The Bootstrap JavaScript CDN link just before the closing `</body>` tag (needed for interactive components like dismissible alerts).

---

### 3.2 Login Page (`login.html`)

**Purpose:** Collect the customer's username and password and submit them to the backend.

**What to build:**

Extend `base.html`. The page content should be a centred card (using Bootstrap's `card` component) containing:

- A heading ("Sign In" or "Customer Login").
- A form that submits via `POST` to the `/login` route.
- A labelled text input for the username with `required` and `autofocus` attributes.
- A labelled password input for the password with `required`.
- A submit button styled as a Bootstrap primary button ("Login").

**UX detail:** The flash message block inherited from `base.html` will automatically show any "Invalid username or password" error above the form without you having to add anything extra to this template.

**What NOT to include:** No links to a registration page (out of scope). No "remember me" checkbox at this stage.

---

### 3.3 Dashboard Page (`dashboard.html`)

**Purpose:** Display the customer's account summary and provide access to deposit, withdrawal, and logout actions.

**What to build:**

Extend `base.html`. The page content should contain:

- A **welcome heading** that includes the customer's name (passed from the route as a template variable), e.g. "Welcome back, Jane Smith."
- An **account summary card** displaying the current balance, formatted as currency (e.g. "$1,250.00"). Make the balance visually prominent — use a larger font or a highlighted card.
- A **Deposit section** containing a small form with a numeric input for the amount and a submit button. This form submits via `POST` to `/deposit`.
- A **Withdraw section** containing an identical form that submits to `/withdraw`.
- The two forms can sit side-by-side in a two-column Bootstrap grid (`col-md-6`) on wider screens, and stack vertically on mobile.

**Logic note:** The balance and customer name are rendered by Jinja2 on the server — the browser receives already-complete HTML. No JavaScript fetch calls are needed.

---

### 3.4 Deposit and Withdraw Forms (within `dashboard.html`)

Both forms share the same structure. For each form:

- The numeric input should have `type="number"`, `min="0.01"`, `step="0.01"`, and `required`. This gives the browser enough information to block the submission of zero, negative, or non-numeric values before the request even reaches Flask.
- Include a clear placeholder label so the customer knows what unit to enter (e.g. "Amount in USD").
- Use distinct button colours to differentiate actions — Bootstrap's `btn-success` (green) for deposit and `btn-warning` or `btn-danger` (orange/red) for withdrawal is a common banking UI convention.

---

### 3.5 Bootstrap Layout Guidelines

Apply these Bootstrap patterns consistently across all pages:

- Wrap all page content in a `container` div for centred, responsive margins.
- Use the `row` and `col-*` grid classes to arrange elements side by side on wider screens.
- Use `card` components to visually group related content (the login form, the balance display, each transaction form).
- Use `mb-3` (margin-bottom) and `mt-4` (margin-top) spacing utilities instead of custom CSS wherever possible.
- Use `form-control` on all `<input>` elements and `form-label` on all `<label>` elements to apply Bootstrap's form styling automatically.
- Reserve `style.css` for only the handful of overrides that Bootstrap does not cover out of the box (e.g. a specific brand colour, font size for the balance figure).

---

## 4. Integration Steps

### 4.1 Tell Flask Where to Find Templates and Static Files

By default Flask looks for templates in a folder called `templates/` directly next to `app.py`. Since this project places templates in `FRONTEND/templates/` (a different location), you must explicitly tell Flask where to look when creating the Flask application object. Pass the path to `FRONTEND/templates` as the `template_folder` argument and the path to `FRONTEND/static` as the `static_folder` argument. Construct these paths relative to the location of `app.py` using Python's `os.path` utilities so they work on any machine regardless of where the project is cloned.

---

### 4.2 Connect Flask to SQLite

Flask does not have a built-in ORM, so the connection to SQLite is made using Python's standard `sqlite3` module directly.

**How it works:**

- When a route needs data, it calls a function from `models.py`.
- That function calls `sqlite3.connect(DB_PATH)` where `DB_PATH` comes from `config.py`.
- It runs the required SQL query using a cursor.
- It calls `connection.commit()` if the query modified data, then `connection.close()`.
- The result (a row or list of rows) is returned to the route handler.

**Row factory:** By default, `sqlite3` returns rows as plain tuples, which means you access columns by index (`row[0]`, `row[1]`). That is fragile. Set the connection's `row_factory` to `sqlite3.Row` immediately after opening it. This makes columns accessible by name (`row['username']`, `row['balance']`), which is far easier to read and maintain.

---

### 4.3 Connect Frontend Forms to Flask Routes

HTML forms connect to Flask routes simply through the `action` and `method` attributes:

- The `action` attribute should be the route URL, e.g. `action="/login"` or `action="/deposit"`. In Jinja2 templates, use Flask's `url_for` helper (`action="{{ url_for('login') }}"`) rather than hard-coding the path, so that if you ever rename a route, all template links update automatically.
- The `method` attribute should be `"post"` for all forms that change data (login, deposit, withdraw). Use `"get"` only for forms that are purely read operations (not applicable here).
- Input field names in the HTML (`name="username"`, `name="amount"`) must exactly match the keys your Flask route reads from the form data. A mismatch means the route receives `None` for that field.

---

### 4.4 Pass Data from Flask to Templates

Flask passes data to templates through the `render_template` function's keyword arguments. For example, calling `render_template('dashboard.html', customer=customer_row, balance=1250.00)` makes both `customer` and `balance` available as variables inside `dashboard.html`. Name these variables clearly and consistently.

Flash messages work differently — Flask's `flash()` function queues a message, and `get_flashed_messages()` (called inside the template) dequeues them. The `base.html` flash block handles this automatically, so route handlers only need to call `flash("message", "category")`.

---

## 5. Validation Rules

Validation happens at two levels: **client-side** (in the browser, before submission) and **server-side** (in Flask, as the authoritative check). Client-side validation is a courtesy to the user; server-side validation is the actual security boundary.

---

### 5.1 Login Validation

| Check | Where | Logic |
|---|---|---|
| Username field is not empty | Client-side (HTML `required`) and server-side | If blank, reject immediately |
| Password field is not empty | Client-side (HTML `required`) and server-side | If blank, reject immediately |
| Username exists in the database | Server-side only | Query the customers table; if no row found, show generic error |
| Password matches stored hash | Server-side only | Use `check_password_hash`; if mismatch, show the same generic error as above |
| Show a single generic error | Server-side | Always say "Invalid username or password" — never reveal which field was wrong |

---

### 5.2 Balance Validation

| Check | Where | Logic |
|---|---|---|
| Balance never goes below zero | Server-side only | Before processing a withdrawal, read the current balance; if `amount > balance`, reject the transaction |
| Balance is always stored as a number | Database + server-side | Treat the balance as a decimal/float; never store it as a string |
| Re-fetch balance on every request | Server-side | Never trust a balance value cached in the session; always query the database for the latest value |

---

### 5.3 Deposit Checks

| Check | Where | Logic |
|---|---|---|
| Amount field is not empty | Client-side (`required`) and server-side | Reject blank submissions |
| Amount is a valid number | Client-side (`type="number"`) and server-side | Attempt to parse the input as a float; if it raises an error, reject |
| Amount is greater than zero | Client-side (`min="0.01"`) and server-side | A zero-value or negative deposit is meaningless; reject with an explanatory message |
| Amount has at most 2 decimal places | Server-side | Round to 2 decimal places before storing to avoid floating-point accumulation errors |

---

### 5.4 Withdrawal Checks

| Check | Where | Logic |
|---|---|---|
| Amount field is not empty | Client-side (`required`) and server-side | Reject blank submissions |
| Amount is a valid number | Client-side (`type="number"`) and server-side | Parse as float; reject on error |
| Amount is greater than zero | Client-side (`min="0.01"`) and server-side | A zero or negative withdrawal makes no sense |
| Amount does not exceed current balance | Server-side only | Read the live balance from the database; if `amount > balance`, flash "Insufficient funds" and redirect without updating |
| Amount has at most 2 decimal places | Server-side | Round before storing |

---

## 6. Testing

### 6.1 Unit Tests

Unit tests verify that individual functions behave correctly in isolation, without starting a web server or touching the real database.

**What to test:**

- **Password hashing and verification** — confirm that hashing a password and then verifying it with the same input returns `True`, and that verifying it with a wrong input returns `False`.
- **Validation logic** — if you extract validation into standalone functions (e.g. `is_valid_amount(value)`), test each function directly with valid inputs, boundary values (exactly zero, exactly the current balance), and invalid inputs (negative numbers, strings, empty values).
- **Balance update logic** — if the "new balance = old balance + amount" calculation is in a function, test that the arithmetic is correct.

**How to structure tests:**

Create a `tests/` folder at the project root. Place a file like `test_auth.py` for auth-related unit tests and `test_validation.py` for validation tests. Use Python's built-in `unittest` module or `pytest` (install via pip). Each test function should be completely independent — it should not rely on state left by a previous test.

---

### 6.2 Integration Tests

Integration tests verify that the Flask routes, business logic, and database all work together correctly. Flask provides a built-in test client that simulates HTTP requests without starting a real server.

**How to set up:**

Create a test configuration that points Flask at an in-memory SQLite database (`:memory:`) rather than `bank.db`. This means every test run starts with a clean, empty database, seeded freshly by calling `init_db()` in the test setup. The real database is never touched by tests.

**Key scenarios to test:**

| Scenario | Expected Outcome |
|---|---|
| POST to `/login` with correct credentials | Redirects to `/dashboard`; session contains `customer_id` |
| POST to `/login` with wrong password | Re-renders login page; session has no `customer_id` |
| GET to `/dashboard` without a session | Redirects to `/login` |
| GET to `/dashboard` with a valid session | Returns 200 status; customer name and balance are in the response body |
| POST to `/deposit` with a valid amount | Balance increases; redirect to dashboard; success flash message present |
| POST to `/deposit` with a negative amount | Balance unchanged; error flash message present |
| POST to `/withdraw` with amount within balance | Balance decreases; redirect to dashboard; success flash message present |
| POST to `/withdraw` with amount exceeding balance | Balance unchanged; "Insufficient funds" message present |
| GET to `/logout` | Session cleared; redirects to login |

---

### 6.3 Manual Testing Checklist

After the automated tests pass, run through this checklist in the browser to catch UI and integration issues that tests may miss:

**Authentication flow:**
- [ ] Open the app root — confirm you are redirected to `/login`.
- [ ] Submit the login form with an empty username — confirm the browser (HTML5 validation) blocks submission.
- [ ] Submit with a valid username but wrong password — confirm "Invalid username or password" appears and no session is created.
- [ ] Submit with correct credentials — confirm redirect to `/dashboard` and the customer's name is shown.
- [ ] While logged in, navigate directly to `/login` — confirm you are redirected to `/dashboard`.

**Dashboard:**
- [ ] Confirm the balance is displayed and formatted correctly (e.g. `$1,250.00`).
- [ ] Confirm the navbar shows a Logout link.
- [ ] Confirm that any flash messages from previous actions are displayed and dismissible.

**Deposit:**
- [ ] Submit the deposit form with no amount — confirm HTML5 validation blocks it.
- [ ] Submit with `0` — confirm rejection.
- [ ] Submit with a negative number — confirm rejection.
- [ ] Submit with a valid amount (e.g. `100`) — confirm the balance increases by exactly that amount.
- [ ] Confirm the success flash message appears on the dashboard after deposit.

**Withdrawal:**
- [ ] Submit with a valid amount below the balance — confirm the balance decreases correctly.
- [ ] Submit with an amount exactly equal to the balance — confirm it succeeds and balance is now `$0.00`.
- [ ] Submit with an amount exceeding the balance — confirm "Insufficient funds" is shown and balance is unchanged.
- [ ] Submit with `0` or negative — confirm rejection.

**Logout:**
- [ ] Click Logout — confirm redirect to `/login`.
- [ ] After logout, attempt to navigate to `/dashboard` directly — confirm redirect back to `/login`.
- [ ] Use the browser's back button after logout — confirm you cannot reach the dashboard.

---

## 7. Deployment

### 7.1 Running Locally (Development)

To run the application on your local machine during development:

1. Open a terminal and navigate to the project root.
2. Activate the virtual environment.
3. Navigate into the `BACKEND` folder (or configure Flask to find `app.py` — set the `FLASK_APP` environment variable to point to `BACKEND/app.py`).
4. Run `flask run` or `python app.py`. Flask will start its built-in development server on `http://127.0.0.1:5000` by default.
5. Open that URL in a browser. The app is live.

**Important:** Flask's built-in development server is single-threaded and not designed for concurrent users. It is only for development and local testing.

---

### 7.2 Environment Variables for Secrets

Never hard-code the `SECRET_KEY` in `config.py` for any environment beyond your own laptop. Instead, read it from an environment variable. Set environment variables in a `.env` file (and add `.env` to `.gitignore` so it is never committed). Use a library like `python-dotenv` (install via pip) to automatically load `.env` into the environment when Flask starts.

---

### 7.3 Production Considerations

If this application were ever moved to a production server, the following changes would be required. These are not immediate tasks for the workshop but are important to be aware of:

| Concern | Development Setting | Production Requirement |
|---|---|---|
| **Debug mode** | `DEBUG=True` | Must be `DEBUG=False` — never expose stack traces to end users |
| **WSGI server** | Flask's built-in dev server | A production WSGI server such as **Gunicorn** (Linux/macOS) or **Waitress** (Windows) must be used instead |
| **HTTPS** | Not required locally | All traffic must be encrypted with TLS; a reverse proxy (Nginx or Apache) terminates SSL in front of Gunicorn |
| **Secret key** | Can be a simple string | Must be a long, randomly generated value stored as an environment variable, never in code |
| **Database** | SQLite file | SQLite is acceptable for low-traffic internal use; for higher load, migrate to PostgreSQL or MySQL |
| **Session security** | Default Flask cookies | Set `SESSION_COOKIE_SECURE=True`, `SESSION_COOKIE_HTTPONLY=True`, and `SESSION_COOKIE_SAMESITE='Lax'` in the Flask config to harden session cookies |
| **Logging** | Console output | Route errors and exceptions to a persistent log file or a logging service |
| **Static files** | Served by Flask | In production, serve `FRONTEND/static/` directly via Nginx for performance; Flask should not serve static assets under load |

---

### 7.4 Preparing for Handoff / Other Developers

Before sharing the project:

1. Ensure `requirements.txt` is up to date by regenerating it.
2. Write a `README.md` at the project root with:
   - A one-paragraph description of the app.
   - Step-by-step setup instructions (clone → create venv → install requirements → run).
   - The default test credentials so another developer can log in immediately.
   - Any known limitations or next steps.
3. Confirm the `bank.db` file is listed in `.gitignore` — the live database should never be committed to source control.
4. Confirm the `venv/` folder is also in `.gitignore` — virtual environments are machine-specific and should never be committed.

---

*This guide is a step-by-step implementation reference for the Banking Web Application. It describes logic and intent — consult the implementation plan ([`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md)) for architecture decisions and scope boundaries.*
