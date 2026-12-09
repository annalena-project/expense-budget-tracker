import pytest
import app as app_module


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