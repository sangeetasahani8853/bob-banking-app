# Banking Web Application — Implementation Plan

---

## 1. Solution Overview

### Objective
Build a lightweight, browser-based banking web application that allows customers to securely log in, view their account balance, and perform basic transactions (deposit and withdrawal) through a clean, responsive interface.

### Scope

**In Scope**
- Customer authentication (login / logout)
- Personalised dashboard with account summary
- View current account balance
- Deposit funds into the account
- Withdraw funds from the account

**Out of Scope**
- Account registration / self-service sign-up
- Multi-account or multi-currency support
- Transfers between accounts
- Admin or teller portal
- Email / SMS notifications
- Payment gateway integration

### Users
| User Type | Description |
|---|---|
| **Customer** | An existing bank customer who logs in to view and manage their own account |

### Functional Requirements
| ID | Requirement |
|---|---|
| FR-01 | The system shall authenticate a customer using a username and password |
| FR-02 | Authenticated customers shall be redirected to a personal dashboard |
| FR-03 | The dashboard shall display the customer's name and current balance |
| FR-04 | A customer shall be able to deposit a positive monetary amount |
| FR-05 | A customer shall be able to withdraw an amount up to the available balance |
| FR-06 | All transaction outcomes (success / failure) shall be communicated to the customer |
| FR-07 | A customer shall be able to log out, terminating their session |

### Non-Functional Requirements
| ID | Requirement |
|---|---|
| NFR-01 | Sessions must be invalidated on logout |
| NFR-02 | Passwords must not be stored in plain text |
| NFR-03 | All sensitive routes must require an active, authenticated session |
| NFR-04 | The UI must be responsive and usable on desktop browsers |
| NFR-05 | The application must be self-contained and runnable without external services |

### Assumptions
- Customer accounts are pre-seeded in the database (no public registration flow).
- A single SQLite file serves as the data store; no migration tooling is required at this stage.
- The application is deployed and accessed on a local or internal network.
- Bootstrap CDN is acceptable for frontend styling (no offline asset bundling required).
- A single currency (e.g. USD) is assumed throughout.

---

## 2. High-Level Architecture

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                          BROWSER (Client)                           │
│                                                                     │
│   ┌───────────────────────────────────────────────────────────┐    │
│   │          FRONTEND  (FRONTEND/)                            │    │
│   │  HTML pages  +  Bootstrap CSS  +  Vanilla JS (forms)     │    │
│   └────────────────────────┬──────────────────────────────────┘    │
└────────────────────────────│────────────────────────────────────────┘
                             │  HTTP Requests (form POST / GET)
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     BACKEND  (BACKEND/)                             │
│                                                                     │
│   ┌───────────────────────────────────────────────────────────┐    │
│   │              Flask Application (app.py)                   │    │
│   │   Routes → Business Logic → Session Management           │    │
│   └────────────────────────┬──────────────────────────────────┘    │
│                             │  SQL queries via SQLite3 / ORM        │
│   ┌─────────────────────────▼─────────────────────────────────┐    │
│   │              Database  (bank.db — SQLite)                  │    │
│   │          Customers table  |  Transactions table           │    │
│   └───────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

### Frontend → Backend → Database Interaction

| Layer | Technology | Role |
|---|---|---|
| **Frontend** | HTML + Bootstrap | Renders UI, captures user input, submits forms |
| **Backend** | Python Flask | Handles HTTP routing, session control, business logic |
| **Database** | SQLite | Persists customer records and transaction history |

### Request Lifecycle

1. **Customer** opens the login page in the browser (`GET /login`).
2. **Frontend** renders the login form (HTML + Bootstrap).
3. Customer submits credentials (`POST /login`).
4. **Flask** validates credentials against the database.
5. On success, Flask creates a server-side session and redirects to the dashboard (`GET /dashboard`).
6. **Dashboard route** queries the database for balance and renders the page.
7. Customer submits a deposit or withdrawal form (`POST /deposit` or `POST /withdraw`).
8. **Flask** applies business rules (e.g. sufficient balance), updates the database, and returns the updated dashboard with a status message.
9. Customer clicks **Logout** (`GET /logout`), session is cleared, and the browser is redirected to `/login`.

---

## 3. Component Design

### Frontend Responsibilities
- Render all pages: Login, Dashboard, and any error/confirmation views.
- Provide Bootstrap-styled, accessible forms for login, deposit, and withdrawal.
- Display flash/status messages returned by the backend (success, error, insufficient funds).
- Enforce basic client-side input constraints (e.g. non-empty fields, positive numbers) to improve UX before submission.
- No business logic resides in the frontend; all decisions are made server-side.

### Backend Responsibilities
- Define all URL routes and map them to handler functions.
- Validate and sanitise every incoming request before processing.
- Authenticate customers and manage session lifecycle (create, verify, destroy).
- Implement business rules:
  - Deposit: amount must be a positive number.
  - Withdrawal: amount must be positive and must not exceed the current balance.
- Communicate with the database to read and write customer and transaction data.
- Return appropriate HTTP responses and pass status messages to the frontend.
- Protect all non-login routes with a session check; redirect unauthenticated requests to `/login`.

### Database Responsibilities
- Persist customer identity and credentials (hashed passwords).
- Maintain the current balance for each customer account.
- Record every transaction (deposit/withdrawal) with amount, type, and timestamp for auditability.
- Provide consistent, transactional writes to prevent balance corruption on concurrent requests.

---

## 4. Folder Structure

```
banking-workshop/
│
├── FRONTEND/                   # All client-side assets
│   ├── templates/              # Jinja2 HTML templates served by Flask
│   │   ├── login.html          # Login page
│   │   ├── dashboard.html      # Main customer dashboard
│   │   └── base.html           # Shared layout (navbar, Bootstrap links)
│   └── static/                 # Static assets (CSS overrides, images)
│       └── style.css           # Custom styles on top of Bootstrap
│
├── BACKEND/                    # All server-side code and data
│   ├── app.py                  # Flask application entry point; all routes
│   ├── models.py               # Data-access layer; database query functions
│   ├── auth.py                 # Authentication helpers (password hashing, session guards)
│   ├── config.py               # App configuration (secret key, DB path, debug flag)
│   └── bank.db                 # SQLite database file (auto-created on first run)
│
├── IMPLEMENTATION_PLAN.md      # This document
└── README.md                   # Setup and run instructions
```

### Responsibility of Each Folder

| Folder / File | Responsibility |
|---|---|
| `FRONTEND/templates/` | HTML page templates rendered by Flask via Jinja2 |
| `FRONTEND/static/` | CSS and any static assets; no logic |
| `BACKEND/app.py` | Route definitions, request handling, session management |
| `BACKEND/models.py` | All SQL interactions; abstracts database access from routes |
| `BACKEND/auth.py` | Password hashing utilities and login-required decorator |
| `BACKEND/config.py` | Centralised configuration; no business logic |
| `BACKEND/bank.db` | SQLite data file; managed by the backend only |

---

## 5. Module Breakdown

### 5.1 Authentication Module

**Purpose:** Control who can access the application and ensure sessions are properly managed.

| Concern | Detail |
|---|---|
| Login | Accept username + password, verify against hashed value in DB, create session on success |
| Session guard | Decorator applied to all protected routes; redirects anonymous users to `/login` |
| Password security | Passwords stored as hashes (e.g. `werkzeug.security` / `bcrypt`); never plain text |
| Logout | Clear session data server-side; redirect to login page |

**Key interactions:** `FRONTEND login form` → `POST /login` → `auth.py` verify → `models.py` fetch customer → session created → redirect to Dashboard.

---

### 5.2 Dashboard Module

**Purpose:** Provide the customer's home screen after login, summarising account status.

| Concern | Detail |
|---|---|
| Display | Show customer name, account number, and current balance |
| Entry point | Acts as the landing page after successful authentication |
| Navigation | Provides links/buttons to Deposit, Withdraw, and Logout actions |

**Key interactions:** `GET /dashboard` → session check → `models.py` fetch balance → `dashboard.html` rendered with customer data.

---

### 5.3 Account Management Module

**Purpose:** Expose and maintain the state of a customer's account balance.

| Concern | Detail |
|---|---|
| Balance read | Query current balance for the logged-in customer |
| Balance update | Atomic update to balance after a validated transaction |
| Data integrity | Balance must never go negative; all writes wrapped in DB transactions |

**Key interactions:** Called internally by the Transactions module after each deposit or withdrawal is validated.

---

### 5.4 Transactions Module

**Purpose:** Handle deposit and withdrawal operations, enforcing business rules before committing any changes.

| Concern | Detail |
|---|---|
| Deposit | Validate amount is numeric and positive; add to balance; record transaction |
| Withdrawal | Validate amount is numeric, positive, and ≤ current balance; subtract from balance; record transaction |
| Transaction log | Each operation creates a transaction record (type, amount, timestamp) |
| User feedback | Flask flash messages communicate success or rule-violation errors back to the dashboard |

**Key interactions:** `FRONTEND deposit/withdraw form` → `POST /deposit` or `POST /withdraw` → business rule check → `models.py` update balance + insert transaction record → redirect to Dashboard with flash message.

---

## 6. Implementation Roadmap

### Development Phases

```
Phase 1 — Foundation
  └─ Project scaffolding (folder structure, Flask app skeleton, config)
  └─ Database initialisation script (creates tables, seeds one test customer)
  └─ Base HTML template with Bootstrap layout
  Dependency: None

Phase 2 — Authentication
  └─ Login route and form
  └─ Password hashing integration
  └─ Session creation and login-required guard
  └─ Logout route
  Dependency: Phase 1 complete

Phase 3 — Dashboard
  └─ Dashboard route (protected)
  └─ Fetch and display customer name and balance
  └─ Flash message display component in base template
  Dependency: Phase 2 complete

Phase 4 — Transactions
  └─ Deposit route, form, and business logic
  └─ Withdrawal route, form, and business logic
  └─ Transaction record persistence
  └─ Balance update in Account Management module
  Dependency: Phase 3 complete

Phase 5 — Polish & Validation
  └─ Client-side input validation (HTML5 constraints)
  └─ Error pages (403 / 404 / generic 500)
  └─ Responsive layout review across common screen sizes
  └─ End-to-end manual test of all user flows
  Dependency: Phase 4 complete
```

### Estimated Effort

| Phase | Effort |
|---|---|
| Phase 1 — Foundation | Small |
| Phase 2 — Authentication | Medium |
| Phase 3 — Dashboard | Small |
| Phase 4 — Transactions | Medium |
| Phase 5 — Polish & Validation | Small |

> Effort levels: **Small** = straightforward, few moving parts · **Medium** = multiple components interacting, requires careful testing.

### Dependencies

| Dependency | Required By | Notes |
|---|---|---|
| Python 3.x + Flask installed | All backend phases | `pip install flask` |
| Bootstrap (CDN) | All frontend phases | No local install needed |
| `werkzeug.security` (bundled with Flask) | Phase 2 | Used for password hashing |
| SQLite3 (Python stdlib) | Phases 1, 4 | No additional install needed |
| Phase 1 complete | Phases 2–5 | Skeleton must exist before features are layered in |
| Phase 2 complete | Phases 3–5 | Auth guard must protect all subsequent routes |
| Phase 3 complete | Phase 4 | Dashboard must exist before transactions post back to it |

---

*This document is a planning-level artefact. It does not contain database schema definitions, SQL scripts, API contracts, or implementation code.*
