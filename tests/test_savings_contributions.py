"""Tests for recording savings contributions."""

from datetime import date
from decimal import Decimal
import re

import pytest


# AI-assisted tests (GitHub Copilot) for SCRUM-51.
def _create_goal(test_db, name="Contribution test goal"):
    """Create a savings goal and return its ID."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO savings_goals (name, target_amount, target_date) "
                "VALUES (%s, %s, %s) RETURNING id",
                (name, Decimal("1000.00"), "2027-12-31"),
            )
            goal_id = cursor.fetchone()[0]
    return goal_id


def _contribution_data(goal_id, amount="12.50", contribution_date="2025-03-15"):
    """Return a valid contribution form payload with selected values overridden."""
    return {
        "goal_id": str(goal_id),
        "amount": amount,
        "date": contribution_date,
    }


# AI-assisted summary assertions (GitHub Copilot) for SCRUM-67.
def test_valid_contribution_is_recorded_and_preserves_selected_period(
    client,
    test_db,
):
    """Store a valid contribution and keep the selected month and year."""
    goal_id = _create_goal(test_db)
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s)",
                (Decimal("100.00"), "March income", "2025-03-05"),
            )
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                (Decimal("20.00"), "March expense", "2025-03-08", "Food"),
            )

    response = client.post(
        "/savings-contributions?budget_year=2025&budget_month=3",
        data=_contribution_data(goal_id, amount="125.50"),
        follow_redirects=True,
    )
    html = response.get_data(as_text=True)
    summary = html.split('<section class="summary-grid"', 1)[1].split(
        "</section>",
        1,
    )[0]

    assert response.status_code == 200
    assert b"Savings contribution of $125.50 added successfully." in response.data
    assert "Monthly Budget" in summary and "$100.00" in summary
    assert "Expenses" in summary and "$20.00" in summary
    assert "Balance" in summary and "$-45.50" in summary
    assert "Monthly Savings" in summary and "$125.50" in summary
    assert re.search(r'<option\s+value="3"\s+selected\s*>', html)
    assert 'name="budget_year"' in html
    assert 'value="2025"' in html

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT goal_id, amount, date FROM savings_contributions"
            )
            record = cursor.fetchone()

    assert record == (goal_id, Decimal("125.50"), date(2025, 3, 15))


def test_multiple_contributions_are_saved_to_their_selected_goals(client, test_db):
    """Associate each submitted contribution with its selected savings goal."""
    first_goal_id = _create_goal(test_db, "First goal")
    second_goal_id = _create_goal(test_db, "Second goal")
    contributions = [
        (first_goal_id, "10.25", "2025-03-10"),
        (first_goal_id, "15.50", "2025-03-11"),
        (second_goal_id, "9.00", "2025-03-12"),
    ]

    for goal_id, amount, contribution_date in contributions:
        response = client.post(
            "/savings-contributions",
            data=_contribution_data(goal_id, amount, contribution_date),
        )
        assert response.status_code == 302

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT goal_id, SUM(amount), COUNT(*) "
                "FROM savings_contributions GROUP BY goal_id ORDER BY goal_id"
            )
            records = cursor.fetchall()

    assert records == [
        (first_goal_id, Decimal("25.75"), 2),
        (second_goal_id, Decimal("9.00"), 1),
    ]


@pytest.mark.parametrize(
    ("goal_id", "message"),
    [
        ("", "Choose a valid savings goal."),
        ("not-an-id", "Choose a valid savings goal."),
        ("999999", "Choose an existing savings goal."),
    ],
    ids=["missing-goal-id", "invalid-goal-id", "nonexistent-goal-id"],
)
def test_invalid_or_nonexistent_goal_ids_are_rejected(
    client,
    test_db,
    goal_id,
    message,
):
    """Reject malformed and unknown goal IDs without recording a contribution."""
    _create_goal(test_db)
    data = _contribution_data(goal_id)

    response = client.post(
        "/savings-contributions",
        data=data,
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert message.encode() in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM savings_contributions")
            assert cursor.fetchone()[0] == 0


@pytest.mark.parametrize(
    ("amount", "message"),
    [
        ("", "Enter a valid contribution amount."),
        ("not-a-number", "Enter a valid contribution amount."),
        ("0", "Enter a contribution amount greater than zero."),
        ("-1.00", "Enter a contribution amount greater than zero."),
        ("NaN", "Enter a finite contribution amount."),
        ("Infinity", "Enter a finite contribution amount."),
        (
            "1.234",
            "Enter a contribution amount with no more than two decimal places.",
        ),
    ],
    ids=[
        "empty-amount",
        "invalid-amount",
        "zero-amount",
        "negative-amount",
        "nan-amount",
        "infinite-amount",
        "too-many-decimal-places",
    ],
)
def test_invalid_contribution_amounts_are_rejected(
    client,
    test_db,
    amount,
    message,
):
    """Reject invalid monetary values without recording a contribution."""
    goal_id = _create_goal(test_db)
    response = client.post(
        "/savings-contributions",
        data=_contribution_data(goal_id, amount=amount),
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert message.encode() in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM savings_contributions")
            assert cursor.fetchone()[0] == 0


@pytest.mark.parametrize(
    "contribution_date",
    ["", "not-a-date", "2025-02-30"],
    ids=["missing-date", "invalid-date", "impossible-date"],
)
def test_invalid_contribution_dates_are_rejected(
    client,
    test_db,
    contribution_date,
):
    """Reject malformed or impossible contribution dates."""
    goal_id = _create_goal(test_db)
    response = client.post(
        "/savings-contributions",
        data=_contribution_data(goal_id, contribution_date=contribution_date),
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Enter a valid contribution date." in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM savings_contributions")
            assert cursor.fetchone()[0] == 0
