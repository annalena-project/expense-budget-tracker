import os

import pytest

os.environ["FLASK_SECRET_KEY"] = "test-only-flask-secret-key"

import app as app_module
import psycopg


@pytest.fixture(autouse=True)
def block_real_database(monkeypatch):
    """Prevent tests from using the real database."""

    def blocked_connection():
        raise RuntimeError("Real database access is not allowed during tests.")

    monkeypatch.setattr(
        app_module, "get_db_connection", blocked_connection
    )


@pytest.fixture
def client():
    """Create a Flask test client."""
    app_module.app.config["TESTING"] = True

    with app_module.app.test_client() as client:
        yield client

@pytest.fixture
def test_db(monkeypatch, block_real_database):
    """Connect tests to the separate test database."""

    def get_test_connection():
        return psycopg.connect(
            host="127.0.0.1",
            port=5433,
            dbname="expense_tracker_test",
            user="test_user",
            password="test_password",
        )

    monkeypatch.setattr(
        app_module, "get_db_connection", get_test_connection
    )

    def clear_test_data():
        with get_test_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT current_database()")

                if cursor.fetchone()[0] != "expense_tracker_test":
                    raise RuntimeError("Wrong test database.")

                # AI-assisted change (GitHub Copilot) for SCRUM-50.
                cursor.execute(
                    "TRUNCATE TABLE income, expense, savings_contributions, "
                    "savings_goals RESTART IDENTITY"
                )

    clear_test_data()

    try:
        yield get_test_connection
    finally:
        clear_test_data()