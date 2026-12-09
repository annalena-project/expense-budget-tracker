import pytest
import app as app_module


def test_testing_mode(client):
    """Check that the application is running in testing mode."""
    assert app_module.app.config["TESTING"] is True


def test_database_protection():
    """Check that tests cannot access the real database."""
    with pytest.raises(RuntimeError, match="Real database access"):
        app_module.get_db_connection()

def test_database_connection(test_db):
    """Check that the application connects to the test database."""
    with app_module.get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            result = cursor.fetchone()

    assert result[0] == "expense_tracker_test"

@pytest.mark.parametrize("run", [1, 2])
def test_database_isolation(test_db, run):
    """Check that each test starts with empty tables."""
    with test_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM income")
            assert cursor.fetchone()[0] == 0

            cursor.execute("SELECT COUNT(*) FROM expense")
            assert cursor.fetchone()[0] == 0

            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s)",
                (100, "Test income", "2026-12-09"),
            )

            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                (50, "Test expense", "2026-12-09", "Food"),
            )