# SecureBank — Banking Web Application

A lightweight, full-stack banking portal built with **Python Flask** (backend) and **Bootstrap 5** (frontend), backed by a **SQLite** database.

---

## Features

| Feature | Route |
|---|---|
| Customer login | `GET / POST /login` |
| Account dashboard with balance | `GET /dashboard` |
| Deposit funds | `POST /deposit` |
| Withdraw funds | `POST /withdraw` |
| Logout | `GET /logout` |

---

## Project Structure

```
banking-workshop/
├── FRONTEND/
│   ├── templates/          # Jinja2 HTML templates
│   │   ├── base.html       # Shared navbar + Bootstrap layout
│   │   ├── login.html      # Login form
│   │   ├── dashboard.html  # Account summary + deposit/withdraw forms
│   │   ├── 404.html        # Not-found error page
│   │   └── 500.html        # Server error page
│   └── static/
│       └── style.css       # Custom CSS overrides
│
├── BACKEND/
│   ├── app.py              # Flask application + all routes
│   ├── models.py           # Database layer (SQLite)
│   ├── auth.py             # Password hashing + login_required decorator
│   └── config.py           # App configuration
│
├── tests/
│   ├── conftest.py         # pytest fixtures (in-memory DB)
│   ├── test_auth.py        # Unit tests for auth helpers
│   └── test_routes.py      # Integration tests for all routes
│
├── requirements.txt
├── IMPLEMENTATION_PLAN.md
└── STEP_BY_STEP_IMPLEMENTATION_GUIDE.md
```

---

## Quick Start

### 1. Prerequisites

- Python 3.8 or higher
- `pip`

Verify with:

```bash
python --version
pip --version
```

### 2. Clone / Download the project

```bash
cd banking-workshop
```

### 3. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

Your terminal prompt will show `(venv)` when the environment is active.

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```powershell
# Windows PowerShell
$env:FLASK_APP = "BACKEND/app.py"
flask run
```

```bash
# macOS / Linux
FLASK_APP=BACKEND/app.py flask run
```

Or run directly:

```bash
python BACKEND/app.py
```

The app starts at **http://127.0.0.1:5000**

---

## Test Credentials

| Username | Password | Starting Balance |
|---|---|---|
| `alice` | `password123` | $1,000.00 |
| `bob` | `password456` | $2,500.00 |

> These accounts are seeded automatically on the first run when the database is empty.

---

## Running the Tests

With the virtual environment active, run from the project root:

```bash
pytest tests/ -v
```

Expected output: **36 passed** — 8 unit tests for auth helpers and 28 integration tests for all routes.

Tests use an in-memory SQLite database and never touch the live `bank.db`.

---

## Configuration

All settings are in [`BACKEND/config.py`](BACKEND/config.py):

| Setting | Default | Description |
|---|---|---|
| `SECRET_KEY` | `dev-secret-key-...` | Flask session signing key — **change in production** |
| `DATABASE` | `BACKEND/bank.db` | Path to SQLite database file |
| `DEBUG` | `True` | Show detailed errors — **set to False in production** |

---

## Production Notes

- Set `DEBUG = False` and use a strong random `SECRET_KEY`.
- Serve with a production WSGI server such as **Gunicorn** (Linux/macOS) or **Waitress** (Windows).
- Place a reverse proxy (Nginx) in front for HTTPS termination.
- `bank.db` is excluded from source control via `.gitignore` — back it up separately.

---

## Reference Documents

- [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) — Architecture and planning
- [`STEP_BY_STEP_IMPLEMENTATION_GUIDE.md`](STEP_BY_STEP_IMPLEMENTATION_GUIDE.md) — Implementation guide
