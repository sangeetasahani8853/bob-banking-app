"""
Integration tests for all Flask routes in BACKEND/app.py.

These tests use Flask's test client with an in-memory SQLite database
(configured in conftest.py).  The real bank.db is never touched.

Seeded credentials (from models.init_db):
  username: alice   password: password123   starting balance: $1,000.00
  username: bob     password: password456   starting balance: $2,500.00
"""


class TestLoginRoute:
    def test_get_login_renders_form(self, client):
        response = client.get("/login")
        assert response.status_code == 200
        assert b"Customer Login" in response.data

    def test_post_login_valid_credentials_redirects_to_dashboard(self, client):
        response = client.post(
            "/login",
            data={"username": "alice", "password": "password123"},
            follow_redirects=False,
        )
        assert response.status_code == 302
        assert "/dashboard" in response.headers["Location"]

    def test_post_login_wrong_password_stays_on_login(self, client):
        response = client.post(
            "/login",
            data={"username": "alice", "password": "wrongpassword"},
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert b"Invalid username or password" in response.data

    def test_post_login_unknown_username_stays_on_login(self, client):
        response = client.post(
            "/login",
            data={"username": "nobody", "password": "password123"},
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert b"Invalid username or password" in response.data

    def test_post_login_missing_fields_shows_error(self, client):
        response = client.post(
            "/login",
            data={"username": "", "password": ""},
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert b"Please enter both" in response.data

    def test_already_logged_in_redirects_to_dashboard(self, logged_in_client):
        response = logged_in_client.get("/login", follow_redirects=False)
        assert response.status_code == 302
        assert "/dashboard" in response.headers["Location"]


class TestDashboardRoute:
    def test_dashboard_without_session_redirects_to_login(self, client):
        response = client.get("/dashboard", follow_redirects=False)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_dashboard_with_session_returns_200(self, logged_in_client):
        response = logged_in_client.get("/dashboard")
        assert response.status_code == 200

    def test_dashboard_shows_customer_name(self, logged_in_client):
        response = logged_in_client.get("/dashboard")
        assert b"Alice Johnson" in response.data

    def test_dashboard_shows_balance(self, logged_in_client):
        response = logged_in_client.get("/dashboard")
        assert b"1000.00" in response.data


class TestDepositRoute:
    def test_deposit_without_session_redirects_to_login(self, client):
        response = client.post(
            "/deposit", data={"amount": "100"}, follow_redirects=False
        )
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_deposit_valid_amount_increases_balance(self, logged_in_client):
        logged_in_client.post(
            "/deposit", data={"amount": "200"}, follow_redirects=True
        )
        response = logged_in_client.get("/dashboard")
        assert b"1200.00" in response.data

    def test_deposit_shows_success_flash(self, logged_in_client):
        response = logged_in_client.post(
            "/deposit", data={"amount": "50"}, follow_redirects=True
        )
        assert b"successful" in response.data.lower()

    def test_deposit_zero_amount_shows_error(self, logged_in_client):
        response = logged_in_client.post(
            "/deposit", data={"amount": "0"}, follow_redirects=True
        )
        assert b"positive number" in response.data.lower()

    def test_deposit_negative_amount_shows_error(self, logged_in_client):
        response = logged_in_client.post(
            "/deposit", data={"amount": "-50"}, follow_redirects=True
        )
        assert b"positive number" in response.data.lower()

    def test_deposit_non_numeric_shows_error(self, logged_in_client):
        response = logged_in_client.post(
            "/deposit", data={"amount": "abc"}, follow_redirects=True
        )
        assert b"positive number" in response.data.lower()

    def test_deposit_does_not_change_balance_on_invalid_amount(self, logged_in_client):
        logged_in_client.post(
            "/deposit", data={"amount": "-100"}, follow_redirects=True
        )
        response = logged_in_client.get("/dashboard")
        assert b"1000.00" in response.data


class TestWithdrawRoute:
    def test_withdraw_without_session_redirects_to_login(self, client):
        response = client.post(
            "/withdraw", data={"amount": "100"}, follow_redirects=False
        )
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_withdraw_valid_amount_decreases_balance(self, logged_in_client):
        logged_in_client.post(
            "/withdraw", data={"amount": "250"}, follow_redirects=True
        )
        response = logged_in_client.get("/dashboard")
        assert b"750.00" in response.data

    def test_withdraw_shows_success_flash(self, logged_in_client):
        response = logged_in_client.post(
            "/withdraw", data={"amount": "100"}, follow_redirects=True
        )
        assert b"successful" in response.data.lower()

    def test_withdraw_exact_balance_succeeds(self, logged_in_client):
        response = logged_in_client.post(
            "/withdraw", data={"amount": "1000"}, follow_redirects=True
        )
        assert b"successful" in response.data.lower()
        assert b"0.00" in response.data

    def test_withdraw_over_balance_shows_insufficient_funds(self, logged_in_client):
        response = logged_in_client.post(
            "/withdraw", data={"amount": "9999"}, follow_redirects=True
        )
        assert b"Insufficient funds" in response.data

    def test_withdraw_over_balance_does_not_change_balance(self, logged_in_client):
        logged_in_client.post(
            "/withdraw", data={"amount": "9999"}, follow_redirects=True
        )
        response = logged_in_client.get("/dashboard")
        assert b"1000.00" in response.data

    def test_withdraw_zero_amount_shows_error(self, logged_in_client):
        response = logged_in_client.post(
            "/withdraw", data={"amount": "0"}, follow_redirects=True
        )
        assert b"positive number" in response.data.lower()

    def test_withdraw_negative_amount_shows_error(self, logged_in_client):
        response = logged_in_client.post(
            "/withdraw", data={"amount": "-100"}, follow_redirects=True
        )
        assert b"positive number" in response.data.lower()


class TestLogoutRoute:
    def test_logout_clears_session_and_redirects_to_login(self, logged_in_client):
        response = logged_in_client.get("/logout", follow_redirects=False)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_after_logout_dashboard_is_inaccessible(self, logged_in_client):
        logged_in_client.get("/logout")
        response = logged_in_client.get("/dashboard", follow_redirects=False)
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]


class TestErrorHandlers:
    def test_404_returns_correct_status(self, client):
        response = client.get("/this-page-does-not-exist")
        assert response.status_code == 404
        assert b"404" in response.data
