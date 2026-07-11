import os

# Base directory of this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Flask secret key — used to sign session cookies.
# Change this to a long random string in any non-development environment.
SECRET_KEY = "dev-secret-key-change-in-production"

# Path to the SQLite database file
DATABASE = os.path.join(BASE_DIR, "bank.db")

# Flask debug mode — set to False in production
DEBUG = True

# Testing mode — overridden to True in the test suite
TESTING = False
