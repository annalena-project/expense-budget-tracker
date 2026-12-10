"""Tests for managing expense records."""

from decimal import Decimal


def test_add_expense(client, test_db):
    """Save an expense using the expense form."""
    response = client.post(
        "/add-expense",
        data={
            "amount": "34.50",
            "description": "Grocery shopping",
            "date": "2026-05-10",
            "category": "Food",
        },
    )

    assert response.status_code == 200
    assert b"Expense of $34.50 was added successfully." in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT amount, description, date, category FROM expense "
                "WHERE amount = %s AND description = %s AND date = %s "
                "AND category = %s",
                (
                    Decimal("34.50"),
                    "Grocery shopping",
                    "2026-05-10",
                    "Food",
                ),
            )
            record = cursor.fetchone()

    assert record is not None
    assert record[0] == Decimal("34.50")
    assert record[1] == "Grocery shopping"
    assert str(record[2]) == "2026-05-10"
    assert record[3] == "Food"


def test_display_saved_expense(client, test_db):
    """Show a saved expense on the home page."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                (
                    Decimal("18.25"),
                    "Bus fare",
                    "2026-06-02",
                    "Transportation",
                ),
            )
            # AI-assisted change (GitHub Copilot) for SCRUM-40.
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                (
                    Decimal("27.50"),
                    "July train ticket",
                    "2026-07-02",
                    "Transportation",
                ),
            )

    response = client.get("/?budget_year=2026&budget_month=6")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    # AI-assisted test update (GitHub Copilot) for SCRUM-58.
    expenses_panel = '<article class="panel records-panel" id="expenses">'
    assert expenses_panel in html
    saved_expenses = html.split(expenses_panel, 1)[1].split("</article>", 1)[0]
    assert "Bus fare" in saved_expenses
    assert "18.25" in saved_expenses
    assert "Transportation" in saved_expenses
    assert "July train ticket" not in saved_expenses
    assert "27.50" not in saved_expenses


def test_edit_expense(client, test_db):
    """Update an existing expense record."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (
                    Decimal("22.00"),
                    "Old expense",
                    "2026-07-01",
                    "Other",
                ),
            )
            entry_id = cursor.fetchone()[0]

    response = client.post(
        f"/edit/expense/{entry_id}",
        data={
            "amount": "48.75",
            "description": "Updated expense",
            "date": "2026-07-05",
            "category": "Shopping",
        },
    )

    assert response.status_code == 200
    assert b"Expense entry updated successfully." in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT amount, description, date, category "
                "FROM expense WHERE id = %s",
                (entry_id,),
            )
            record = cursor.fetchone()

    assert record is not None
    assert record[0] == Decimal("48.75")
    assert record[1] == "Updated expense"
    assert str(record[2]) == "2026-07-05"
    assert record[3] == "Shopping"


def test_delete_expense(client, test_db):
    """Delete an existing expense record with a POST request."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (
                    Decimal("12.00"),
                    "Coffee",
                    "2026-08-12",
                    "Food",
                ),
            )
            entry_id = cursor.fetchone()[0]

    response = client.post(
        f"/delete/expense/{entry_id}",
        follow_redirects=True,
    )

    assert response.status_code == 200

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM expense WHERE id = %s", (entry_id,))
            assert cursor.fetchone() is None