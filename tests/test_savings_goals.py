"""Tests for creating and displaying savings goals."""

from decimal import Decimal
import re

import pytest


# AI-assisted tests (GitHub Copilot) for SCRUM-47.
def test_create_savings_goal_saves_record(client, test_db):
    """Create a savings goal and verify its saved database values."""
    response = client.post(
        "/savings-goals",
        data={
            "goal_name": "Emergency fund",
            "target_amount": "2500.50",
            "target_date": "2027-06-30",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Savings goal created successfully." in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, target_amount, target_date "
                "FROM savings_goals WHERE name = %s",
                ("Emergency fund",),
            )
            record = cursor.fetchone()

    assert record is not None
    assert record[0] == "Emergency fund"
    assert record[1] == Decimal("2500.50")
    assert str(record[2]) == "2027-06-30"


def test_display_saved_savings_goal(client, test_db):
    """Display saved goal details and its initial savings progress."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO savings_goals (name, target_amount, target_date) "
                "VALUES (%s, %s, %s)",
                ("New laptop", Decimal("1250.50"), "2027-08-15"),
            )

    response = client.get(
        "/",
        query_string={"budget_year": "2025", "budget_month": "3"},
    )

    assert response.status_code == 200
    assert b"New laptop" in response.data
    assert b"$1,250.50" in response.data
    assert b"2027-08-15" in response.data
    assert b"$0.00" in response.data
    assert b"0%" in response.data


def test_savings_goal_progress_sums_contributions(client, test_db):
    """Display the total contributions and progress for each savings goal."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO savings_goals (name, target_amount, target_date) "
                "VALUES (%s, %s, %s) RETURNING id",
                ("Camera fund", Decimal("200.00"), "2027-08-15"),
            )
            goal_id = cursor.fetchone()[0]
            cursor.executemany(
                "INSERT INTO savings_contributions (goal_id, amount, date) "
                "VALUES (%s, %s, %s)",
                [
                    (goal_id, Decimal("25.00"), "2026-03-10"),
                    (goal_id, Decimal("75.00"), "2026-04-10"),
                ],
            )

    response = client.get("/")

    assert response.status_code == 200
    assert b"$100.00" in response.data
    assert b"50%" in response.data
    assert b'role="progressbar"' in response.data
    assert b'aria-valuenow="50"' in response.data


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("goal_name", "", "Enter a goal name."),
        ("goal_name", "   ", "Enter a goal name."),
        ("target_amount", "abc", "Enter a valid target amount."),
        ("target_amount", "", "Enter a valid target amount."),
        ("target_amount", "0", "Enter a target amount greater than zero."),
        ("target_amount", "-10.00", "Enter a target amount greater than zero."),
        (
            "target_amount",
            "800.001",
            "Enter a target amount with no more than two decimal places.",
        ),
        ("target_amount", "NaN", "Enter a target amount greater than zero."),
        ("target_amount", "Infinity", "Enter a target amount greater than zero."),
        ("target_date", "not-a-date", "Enter a valid target date."),
        ("target_date", "2027-02-30", "Enter a valid target date."),
    ],
    ids=[
        "missing-name",
        "whitespace-name",
        "letters-in-amount",
        "empty-amount",
        "zero-amount",
        "negative-amount",
        "excess-decimal-places",
        "nan-amount",
        "infinite-amount",
        "invalid-date",
        "impossible-date",
    ],
)
def test_invalid_savings_goal_values_are_rejected(
    client,
    test_db,
    field,
    value,
    message,
):
    """Reject invalid savings goal values without saving a record."""
    data = {
        "goal_name": "Travel fund",
        "target_amount": "800.00",
        "target_date": "2027-12-01",
    }
    data[field] = value

    response = client.post(
        "/savings-goals?budget_year=2025&budget_month=3",
        data=data,
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert message.encode() in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM savings_goals")
            assert cursor.fetchone()[0] == 0


def test_savings_goal_creation_preserves_selected_period(client, test_db):
    """Keep the selected month and year after creating a savings goal."""
    response = client.post(
        "/savings-goals",
        query_string={"budget_year": "2025", "budget_month": "3"},
        data={
            "goal_name": "Holiday",
            "target_amount": "900.00",
            "target_date": "2027-11-01",
        },
        follow_redirects=True,
    )

    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert re.search(r'<option\s+value="3"\s+selected\s*>', html)
    assert 'name="budget_year"' in html
    assert 'value="2025"' in html
