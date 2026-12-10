"""Tests for monthly budget summaries."""

from datetime import datetime
from decimal import Decimal
import re

import pytest

import app as app_module


# AI-assisted tests (GitHub Copilot) for SCRUM-39.
SELECTED_YEAR = 2025
SELECTED_MONTH = 3


def _insert_income(test_db, amount, description, entry_date):
    """Insert an income record and return its database ID."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s) RETURNING id",
                (amount, description, entry_date),
            )
            return cursor.fetchone()[0]


def _insert_expense(test_db, amount, description, entry_date):
    """Insert an expense record and return its database ID."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (amount, description, entry_date, "Other"),
            )
            return cursor.fetchone()[0]


def _summary_html(response):
    """Return the summary cards from a homepage response."""
    html = response.get_data(as_text=True)
    assert '<section class="summary-grid"' in html
    return html.split('<section class="summary-grid"', 1)[1].split("</section>", 1)[0]


def _assert_summary(response, monthly_budget, expenses, balance):
    """Check the selected month's summary values."""
    summary = _summary_html(response)
    assert "Monthly Budget" in summary
    assert monthly_budget in summary
    assert expenses in summary
    assert balance in summary


def _assert_selected_period(response, year, month):
    """Check the selected year and month in the selector."""
    html = response.get_data(as_text=True)
    assert re.search(rf'<option\s+value="{month}"\s+selected\s*>', html)
    assert f'name="budget_year"' in html
    assert f'value="{year}"' in html


def test_summary_uses_only_selected_month_and_year(client, test_db):
    """Sum selected-period income and expenses, excluding other periods."""
    _insert_income(test_db, Decimal("100.25"), "March income one", "2025-03-05")
    _insert_income(test_db, Decimal("25.75"), "March income two", "2025-03-20")
    _insert_income(test_db, Decimal("700.00"), "April income", "2025-04-02")
    _insert_income(test_db, Decimal("900.00"), "Other year income", "2026-03-02")
    _insert_expense(test_db, Decimal("25.50"), "March expense one", "2025-03-08")
    _insert_expense(test_db, Decimal("10.25"), "March expense two", "2025-03-18")
    _insert_expense(test_db, Decimal("300.00"), "April expense", "2025-04-05")
    _insert_expense(test_db, Decimal("400.00"), "Other year expense", "2026-03-06")

    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )

    assert response.status_code == 200
    _assert_summary(response, "$126.00", "$35.75", "$90.25")
    _assert_selected_period(response, SELECTED_YEAR, SELECTED_MONTH)


def test_summary_subtracts_selected_month_savings(client, test_db):
    """Subtract selected-month contributions from the monthly balance."""
    _insert_income(test_db, Decimal("100.00"), "March income", "2025-03-05")
    _insert_expense(test_db, Decimal("20.00"), "March expense", "2025-03-08")
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO savings_goals (name, target_amount, target_date) "
                "VALUES (%s, %s, %s) RETURNING id",
                ("Trip fund", Decimal("500.00"), "2026-08-15"),
            )
            goal_id = cursor.fetchone()[0]
            cursor.executemany(
                "INSERT INTO savings_contributions (goal_id, amount, date) "
                "VALUES (%s, %s, %s)",
                [
                    (goal_id, Decimal("25.00"), "2025-03-10"),
                    (goal_id, Decimal("5.25"), "2025-03-20"),
                    (goal_id, Decimal("300.00"), "2025-04-02"),
                    (goal_id, Decimal("400.00"), "2026-03-02"),
                ],
            )

    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )

    summary = _summary_html(response)
    assert "Monthly Savings" in summary
    assert "$30.25" in summary
    assert "$49.75" in summary


def test_empty_selected_month_displays_zero(client, test_db):
    """Display zero totals when the selected month has no records."""
    response = client.get(
        "/",
        query_string={"budget_year": "2001", "budget_month": "2"},
    )

    assert response.status_code == 200
    summary = _summary_html(response)
    for label in ("Monthly Budget", "Expenses", "Balance", "Monthly Savings"):
        assert label in summary
    assert summary.count("$0.00") == 4


# AI-assisted tests (GitHub Copilot) for SCRUM-67.
@pytest.mark.parametrize(
    ("failed_loader", "error_message"),
    [
        ("income", "Could not load income records. Please try again."),
        ("expense", "Could not load expenses. Please try again."),
        ("savings", "Could not load savings contributions. Please try again."),
    ],
)
def test_summary_hides_totals_when_financial_data_cannot_load(
    client,
    test_db,
    monkeypatch,
    failed_loader,
    error_message,
):
    """Do not show financial summary totals when required data fails to load."""
    if failed_loader == "savings":
        monkeypatch.setattr(
            app_module,
            "load_monthly_savings",
            lambda year, month: (None, error_message),
        )
    else:
        monkeypatch.setattr(
            app_module,
            "load_entries",
            lambda year, month, monthly_savings: (
                [],
                error_message if failed_loader == "income" else None,
                [],
                error_message if failed_loader == "expense" else None,
                None,
            ),
        )

    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert '<section class="summary-grid"' not in html
    assert error_message in html


def test_current_month_and_year_are_selected_by_default(client, test_db):
    """Select the current month and year when no period is provided."""
    current_date = datetime.now()

    response = client.get("/")

    assert response.status_code == 200
    _assert_selected_period(response, current_date.year, current_date.month)


@pytest.mark.parametrize(
    ("query", "message"),
    [
        (
            {"budget_year": "2025", "budget_month": "0"},
            "Month must be between 1 and 12.",
        ),
        (
            {"budget_year": "2025", "budget_month": "13"},
            "Month must be between 1 and 12.",
        ),
        (
            {"budget_year": "2025", "budget_month": "1.5"},
            "Month must be a whole number from 1 to 12.",
        ),
        (
            {"budget_year": "1999", "budget_month": "3"},
            "Year must be between 2000 and 2100.",
        ),
        (
            {"budget_year": "2101", "budget_month": "3"},
            "Year must be between 2000 and 2100.",
        ),
        (
            {"budget_year": "2025.5", "budget_month": "3"},
            "Year must be a whole number from 2000 to 2100.",
        ),
        (
            {"budget_year": "2025"},
            "Choose both a month and year.",
        ),
    ],
    ids=[
        "month-below-range",
        "month-above-range",
        "fractional-month",
        "year-below-range",
        "year-above-range",
        "fractional-year",
        "missing-month",
    ],
)
def test_invalid_period_selection_shows_error(client, test_db, query, message):
    """Show an error and use current-period defaults for invalid selections."""
    current_date = datetime.now()

    response = client.get("/", query_string=query)

    assert response.status_code == 200
    assert message.encode() in response.data
    _assert_selected_period(response, current_date.year, current_date.month)


def test_adding_income_updates_selected_month_summary(client, test_db):
    """Include newly added income in the selected monthly budget."""
    response = client.post(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
        data={
            "amount": "125.50",
            "description": "New monthly income",
            "date": "2025-03-12",
        },
    )

    assert response.status_code == 200
    assert b"Income of $125.50 was added successfully." in response.data
    _assert_summary(response, "$125.50", "$0.00", "$125.50")
    _assert_selected_period(response, SELECTED_YEAR, SELECTED_MONTH)


def test_adding_expense_updates_selected_month_summary(client, test_db):
    """Include newly added expenses in the selected monthly summary."""
    response = client.post(
        "/add-expense",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
        data={
            "amount": "25.50",
            "description": "New monthly expense",
            "date": "2025-03-12",
            "category": "Food",
        },
    )

    assert response.status_code == 200
    assert b"Expense of $25.50 was added successfully." in response.data
    _assert_summary(response, "$0.00", "$25.50", "$-25.50")
    _assert_selected_period(response, SELECTED_YEAR, SELECTED_MONTH)


@pytest.mark.parametrize(
    ("entry_type", "expected_totals"),
    [
        ("income", ("$175.00", "$20.00", "$155.00")),
        ("expense", ("$100.00", "$45.00", "$55.00")),
    ],
    ids=["editing-income", "editing-expense"],
)
def test_editing_records_updates_selected_month_summary(
    client,
    test_db,
    entry_type,
    expected_totals,
):
    """Refresh monthly totals after editing an income or expense."""
    if entry_type == "income":
        entry_id = _insert_income(
            test_db,
            Decimal("100.00"),
            "Income before edit",
            "2025-03-10",
        )
        _insert_expense(
            test_db,
            Decimal("20.00"),
            "Base monthly expense",
            "2025-03-11",
        )
    else:
        entry_id = _insert_expense(
            test_db,
            Decimal("20.00"),
            "Expense before edit",
            "2025-03-10",
        )
        _insert_income(
            test_db,
            Decimal("100.00"),
            "Base monthly income",
            "2025-03-11",
        )

    data = {
        "amount": "175.00" if entry_type == "income" else "45.00",
        "description": "Updated monthly record",
        "date": "2025-03-12",
    }
    if entry_type == "expense":
        data["category"] = "Shopping"

    response = client.post(
        f"/edit/{entry_type}/{entry_id}",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
        data=data,
    )

    assert response.status_code == 200
    assert b"entry updated successfully." in response.data
    _assert_summary(response, *expected_totals)
    _assert_selected_period(response, SELECTED_YEAR, SELECTED_MONTH)


@pytest.mark.parametrize(
    ("entry_type", "expected_totals"),
    [
        ("income", ("$0.00", "$20.00", "$-20.00")),
        ("expense", ("$100.00", "$0.00", "$100.00")),
    ],
    ids=["deleting-income", "deleting-expense"],
)
def test_deleting_records_updates_selected_month_summary(
    client,
    test_db,
    entry_type,
    expected_totals,
):
    """Refresh monthly totals after deleting an income or expense."""
    if entry_type == "income":
        entry_id = _insert_income(
            test_db,
            Decimal("100.00"),
            "Income to delete",
            "2025-03-10",
        )
        _insert_expense(
            test_db,
            Decimal("20.00"),
            "Base monthly expense",
            "2025-03-11",
        )
    else:
        entry_id = _insert_expense(
            test_db,
            Decimal("20.00"),
            "Expense to delete",
            "2025-03-10",
        )
        _insert_income(
            test_db,
            Decimal("100.00"),
            "Base monthly income",
            "2025-03-11",
        )

    response = client.post(
        f"/delete/{entry_type}/{entry_id}",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    _assert_summary(response, *expected_totals)
    _assert_selected_period(response, SELECTED_YEAR, SELECTED_MONTH)
