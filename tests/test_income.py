"""Tests for managing income records."""

from decimal import Decimal


def test_add_income(client, test_db):
    """Save income using the home page form."""
    response = client.post(
        "/",
        data={
            "amount": "125.50",
            "description": "Monthly salary",
            "date": "2026-01-15",
        },
    )

    assert response.status_code == 200
    assert b"Income of $125.50 was added successfully." in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT amount, description, date FROM income "
                "WHERE amount = %s AND description = %s",
                (Decimal("125.50"), "Monthly salary"),
            )
            record = cursor.fetchone()

    assert record is not None
    assert record[0] == Decimal("125.50")
    assert record[1] == "Monthly salary"
    assert str(record[2]) == "2026-01-15"


def test_display_saved_income(client, test_db):
    """Show a saved income record on the home page."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s)",
                (Decimal("82.75"), "Freelance work", "2026-02-10"),
            )
            # AI-assisted change (GitHub Copilot) for SCRUM-40.
            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s)",
                (Decimal("16.40"), "March bonus", "2026-03-10"),
            )

    response = client.get("/?budget_year=2026&budget_month=2")

    assert response.status_code == 200
    assert b"Freelance work" in response.data
    assert b"82.75" in response.data
    assert b"March bonus" not in response.data
    assert b"16.40" not in response.data


def test_edit_income(client, test_db):
    """Update an existing income record."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s) RETURNING id",
                (Decimal("60.00"), "Old description", "2026-03-01"),
            )
            entry_id = cursor.fetchone()[0]

    response = client.post(
        f"/edit/income/{entry_id}",
        data={
            "amount": "95.25",
            "description": "Updated description",
            "date": "2026-03-05",
        },
    )

    assert response.status_code == 200
    assert b"Income entry updated successfully." in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT amount, description, date FROM income WHERE id = %s",
                (entry_id,),
            )
            record = cursor.fetchone()

    assert record is not None
    assert record[0] == Decimal("95.25")
    assert record[1] == "Updated description"
    assert str(record[2]) == "2026-03-05"


def test_delete_income(client, test_db):
    """Delete an existing income record with a POST request."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s) RETURNING id",
                (Decimal("40.00"), "One-time payment", "2026-04-12"),
            )
            entry_id = cursor.fetchone()[0]

    response = client.post(
        f"/delete/income/{entry_id}",
        follow_redirects=True,
    )

    assert response.status_code == 200

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM income WHERE id = %s", (entry_id,))
            assert cursor.fetchone() is None