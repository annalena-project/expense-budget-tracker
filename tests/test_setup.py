import pytest
import app as app_module


def test_testing_mode(client):
    """Check that the application is running in testing mode."""
    assert app_module.app.config["TESTING"] is True


def test_database_protection():
    """Check that tests cannot access the real database."""
    with pytest.raises(RuntimeError, match="Real database access"):
        app_module.get_db_connection()