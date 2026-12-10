"""Tests for form validation and balance calculations."""

from decimal import Decimal

import app as app_module
import pytest


# AI-assisted validation cases for SCRUM-90.
@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("amount", "-5", "Enter an income amount greater than zero."),
        ("amount", "0", "Enter an income amount greater than zero."),
        ("amount", "abc", "Enter a valid income amount."),
        ("amount", "", "Enter a valid income amount."),
        ("amount", "NaN", "Enter an income amount greater than zero."),
        ("amount", "Infinity", "Enter an income amount greater than zero."),
        (
            "amount",
            "25.001",
            "Enter an income amount with no more than two decimal places.",
        ),
        ("description", "", "Enter a description."),
        ("date", "not-a-date", "Enter a valid date."),
    ],
    ids=[
        "negative-amount",
        "zero-amount",
        "letters-in-amount",
        "empty-amount",
        "nan-amount",
        "infinity-amount",
        "excess-decimal-places",
        "empty-description",
        "invalid-date",
    ],
)
def test_income_validation(client, test_db, field, value, message):
    """Reject invalid income form values."""
    data = {
        "amount": "25.00",
        "description": "Test income",
        "date": "2026-09-10",
    }
    data[field] = value

    response = client.post("/", data=data)

    assert response.status_code == 200
    assert message.encode() in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM income")
            assert cursor.fetchone()[0] == 0


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("amount", "-5", "Enter an expense amount greater than zero."),
        ("amount", "0", "Enter an expense amount greater than zero."),
        ("amount", "abc", "Enter a valid expense amount."),
        ("amount", "", "Enter a valid expense amount."),
        ("amount", "NaN", "Enter an expense amount greater than zero."),
        ("amount", "Infinity", "Enter an expense amount greater than zero."),
        (
            "amount",
            "25.001",
            "Enter an expense amount with no more than two decimal places.",
        ),
        ("description", "", "Enter a description."),
        ("date", "not-a-date", "Enter a valid date."),
        ("category", "Invalid", "Choose a valid expense category."),
    ],
    ids=[
        "negative-amount",
        "zero-amount",
        "letters-in-amount",
        "empty-amount",
        "nan-amount",
        "infinity-amount",
        "excess-decimal-places",
        "empty-description",
        "invalid-date",
        "invalid-category",
    ],
)
def test_expense_validation(client, test_db, field, value, message):
    """Reject invalid expense form values."""
    data = {
        "amount": "25.00",
        "description": "Test expense",
        "date": "2026-09-10",
        "category": "Food",
    }
    data[field] = value

    response = client.post("/add-expense", data=data)

    assert response.status_code == 200
    assert message.encode() in response.data

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM expense")
            assert cursor.fetchone()[0] == 0


@pytest.mark.parametrize("entry_type", ["income", "expense"])
def test_edit_rejects_amounts_with_more_than_two_decimal_places(
    client,
    test_db,
    entry_type,
):
    """Reject over-precision monetary amounts when editing records."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            if entry_type == "income":
                cursor.execute(
                    "INSERT INTO income (amount, description, date) "
                    "VALUES (%s, %s, %s) RETURNING id",
                    (Decimal("25.00"), "Existing income", "2026-09-10"),
                )
            else:
                cursor.execute(
                    "INSERT INTO expense (amount, description, date, category) "
                    "VALUES (%s, %s, %s, %s) RETURNING id",
                    (
                        Decimal("25.00"),
                        "Existing expense",
                        "2026-09-10",
                        "Food",
                    ),
                )
            entry_id = cursor.fetchone()[0]

    data = {
        "amount": "25.001",
        "description": "Updated record",
        "date": "2026-09-12",
    }
    if entry_type == "expense":
        data["category"] = "Food"

    response = client.post(f"/edit/{entry_type}/{entry_id}", data=data)

    assert response.status_code == 200
    assert (
        f"Enter an {entry_type} amount with no more than two decimal places."
        .encode()
        in response.data
    )

    with test_db() as connection:
        with connection.cursor() as cursor:
            table = "income" if entry_type == "income" else "expense"
            cursor.execute(f"SELECT amount FROM {table} WHERE id = %s", (entry_id,))
            assert cursor.fetchone()[0] == Decimal("25.00")


def test_empty_database_totals(test_db):
    """Return zero totals when there are no records."""
    _, income_error, _, expense_error, totals = app_module.load_entries()

    assert income_error is None
    assert expense_error is None
    assert totals == {
        "income": "$0.00",
        "expenses": "$0.00",
        "balance": "$0.00",
    }


@pytest.mark.parametrize(
    ("income_amount", "expense_amount", "expected_totals"),
    [
        (
            Decimal("100.00"),
            Decimal("40.00"),
            {
                "income": "$100.00",
                "expenses": "$40.00",
                "balance": "$60.00",
            },
        ),
        (
            Decimal("35.00"),
            Decimal("80.00"),
            {
                "income": "$35.00",
                "expenses": "$80.00",
                "balance": "$-45.00",
            },
        ),
        (
            Decimal("50.00"),
            Decimal("50.00"),
            {
                "income": "$50.00",
                "expenses": "$50.00",
                "balance": "$0.00",
            },
        ),
    ],
    ids=["positive-balance", "negative-balance", "zero-balance"],
)
def test_balance_scenarios(test_db, income_amount, expense_amount, expected_totals):
    """Calculate balances for income and expense amounts."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s)",
                (income_amount, "Balance income", "2026-09-10"),
            )
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                (expense_amount, "Balance expense", "2026-09-10", "Other"),
            )

    _, income_error, _, expense_error, totals = app_module.load_entries()

    assert income_error is None
    assert expense_error is None
    assert totals == expected_totals


def test_totals_include_multiple_records(test_db):
    """Include every income and expense record in the totals."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s)",
                [
                    (Decimal("50.00"), "First income", "2026-09-10"),
                    (Decimal("25.75"), "Second income", "2026-09-11"),
                    (Decimal("4.25"), "Third income", "2026-09-12"),
                ],
            )
            cursor.executemany(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                [
                    (Decimal("20.00"), "First expense", "2026-09-10", "Food"),
                    (Decimal("5.00"), "Second expense", "2026-09-11", "Other"),
                ],
            )

    _, income_error, _, expense_error, totals = app_module.load_entries()

    assert income_error is None
    assert expense_error is None
    assert totals == {
        "income": "$80.00",
        "expenses": "$25.00",
        "balance": "$55.00",
    }


def test_decimal_totals_are_accurate(test_db):
    """Keep decimal monetary totals accurate."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s)",
                [
                    (Decimal("0.10"), "First small income", "2026-09-10"),
                    (Decimal("0.20"), "Second small income", "2026-09-11"),
                ],
            )
            cursor.executemany(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                [
                    (Decimal("0.05"), "First small expense", "2026-09-10", "Food"),
                    (Decimal("0.05"), "Second small expense", "2026-09-11", "Other"),
                ],
            )

    _, income_error, _, expense_error, totals = app_module.load_entries()

    assert income_error is None
    assert expense_error is None
    assert totals == {
        "income": "$0.30",
        "expenses": "$0.10",
        "balance": "$0.20",
    }