"""
Unit tests for BACKEND/auth.py

Tests are isolated — no Flask app context or database required.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "BACKEND"))

from auth import hash_password, verify_password


class TestHashPassword:
    def test_returns_a_string(self):
        result = hash_password("mypassword")
        assert isinstance(result, str)

    def test_hash_is_not_plain_text(self):
        plain = "mypassword"
        hashed = hash_password(plain)
        assert hashed != plain

    def test_same_input_produces_different_hashes(self):
        """werkzeug uses a random salt, so two hashes of the same password differ."""
        h1 = hash_password("same")
        h2 = hash_password("same")
        assert h1 != h2


class TestVerifyPassword:
    def test_correct_password_returns_true(self):
        plain = "correct_password"
        hashed = hash_password(plain)
        assert verify_password(plain, hashed) is True

    def test_wrong_password_returns_false(self):
        hashed = hash_password("correct_password")
        assert verify_password("wrong_password", hashed) is False

    def test_empty_password_returns_false(self):
        hashed = hash_password("somepassword")
        assert verify_password("", hashed) is False

    def test_case_sensitive(self):
        hashed = hash_password("Password")
        assert verify_password("password", hashed) is False

    def test_returns_bool(self):
        hashed = hash_password("x")
        result = verify_password("x", hashed)
        assert isinstance(result, bool)
