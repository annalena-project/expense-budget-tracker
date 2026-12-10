"""Tests for selected-period income and expense comparisons."""

from decimal import Decimal

import pytest

import app as app_module


# AI-assisted tests (GitHub Copilot) for SCRUM-63.
SELECTED_YEAR = 2025
SELECTED_MONTH = 3


def _insert_income(test_db, amount, description, entry_date):
    """Insert an income record."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO income (amount, description, date) "
                "VALUES (%s, %s, %s)",
                (amount, description, entry_date),
            )


def _insert_expense(test_db, amount, description, entry_date, category="Food"):
    """Insert an expense record."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                (amount, description, entry_date, category),
            )


def _comparison_chart(response):
    """Return the income-versus-expenses chart markup."""
    html = response.get_data(as_text=True)
    assert 'id="income-expense-heading"' in html
    return html.split('id="income-expense-heading"', 1)[1].split("</section>", 1)[0]


def test_comparison_totals_use_only_selected_month_and_year(test_db):
    """Exclude income and expenses outside the selected month and year."""
    _insert_income(test_db, Decimal("100.00"), "March income", "2025-03-05")
    _insert_income(test_db, Decimal("500.00"), "April income", "2025-04-05")
    _insert_income(test_db, Decimal("900.00"), "Other year income", "2026-03-05")
    _insert_expense(test_db, Decimal("35.75"), "March expense", "2025-03-10")
    _insert_expense(test_db, Decimal("200.00"), "April expense", "2025-04-10")
    _insert_expense(test_db, Decimal("400.00"), "Other year expense", "2026-03-10")

    income, income_error, expenses, expense_error, totals = app_module.load_entries(
        SELECTED_YEAR,
        SELECTED_MONTH,
    )

    assert income_error is None
    assert expense_error is None
    assert [entry["description"] for entry in income] == ["March income"]
    assert [entry["description"] for entry in expenses] == ["March expense"]
    assert totals["income"] == "$100.00"
    assert totals["expenses"] == "$35.75"
    assert totals["income_expense_difference"] == "$64.25"


@pytest.mark.parametrize(
    ("income_amount", "expense_amount", "expected_difference"),
    [
        (Decimal("100.00"), Decimal("40.00"), "$60.00"),
        (Decimal("35.00"), Decimal("80.00"), "$-45.00"),
        (Decimal("50.00"), Decimal("50.00"), "$0.00"),
    ],
    ids=["positive-difference", "negative-difference", "zero-difference"],
)
def test_difference_handles_positive_negative_and_zero(
    test_db,
    income_amount,
    expense_amount,
    expected_difference,
):
    """Calculate differences of each sign using the selected-period totals."""
    _insert_income(test_db, income_amount, "Comparison income", "2025-03-10")
    _insert_expense(test_db, expense_amount, "Comparison expense", "2025-03-11")

    *_, totals = app_module.load_entries(SELECTED_YEAR, SELECTED_MONTH)

    assert totals["income_expense_difference"] == expected_difference


def test_comparison_difference_uses_decimal_arithmetic(test_db):
    """Avoid floating-point error when calculating the difference."""
    _insert_income(test_db, Decimal("0.10"), "Small income one", "2025-03-01")
    _insert_income(test_db, Decimal("0.20"), "Small income two", "2025-03-02")
    _insert_expense(test_db, Decimal("0.05"), "Small expense one", "2025-03-03")
    _insert_expense(test_db, Decimal("0.05"), "Small expense two", "2025-03-04")

    *_, totals = app_module.load_entries(SELECTED_YEAR, SELECTED_MONTH)

    assert totals["income"] == "$0.30"
    assert totals["expenses"] == "$0.10"
    assert totals["income_expense_difference"] == "$0.20"


def test_chart_displays_selected_period_amounts_and_difference(client, test_db):
    """Render the selected-period income, expenses, and their difference."""
    _insert_income(test_db, Decimal("126.00"), "Selected income", "2025-03-05")
    _insert_income(test_db, Decimal("700.00"), "Other month income", "2025-04-05")
    _insert_expense(test_db, Decimal("35.75"), "Selected expense", "2025-03-10")
    _insert_expense(test_db, Decimal("300.00"), "Other month expense", "2025-04-10")

    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    chart = _comparison_chart(response)

    assert response.status_code == 200
    assert "Income" in chart and "$126.00" in chart
    assert "Expenses" in chart and "$35.75" in chart
    assert "Income minus expenses:" in chart and "$90.25" in chart
    assert "$700.00" not in chart
    assert "$300.00" not in chart


def test_savings_reduce_balance_without_changing_comparison_difference(
    client,
    test_db,
):
    """Subtract selected-month savings from balance, not comparison difference."""
    _insert_income(test_db, Decimal("100.00"), "March income", "2025-03-05")
    _insert_expense(test_db, Decimal("40.00"), "March expense", "2025-03-08")
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO savings_goals (name, target_amount, target_date) "
                "VALUES (%s, %s, %s) RETURNING id",
                ("Comparison savings", Decimal("500.00"), "2027-01-01"),
            )
            goal_id = cursor.fetchone()[0]
            cursor.executemany(
                "INSERT INTO savings_contributions (goal_id, amount, date) "
                "VALUES (%s, %s, %s)",
                [
                    (goal_id, Decimal("15.25"), "2025-03-12"),
                    (goal_id, Decimal("200.00"), "2025-04-12"),
                ],
            )

    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    chart = _comparison_chart(response)
    summary = response.get_data(as_text=True).split(
        '<section class="summary-grid"',
        1,
    )[1].split("</section>", 1)[0]

    assert "$60.00" in chart
    assert "$44.75" in summary
    assert "$15.25" in summary


def test_empty_records_display_zero_comparison(client, test_db):
    """Display zero amounts and difference when selected-period records are empty."""
    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    chart = _comparison_chart(response)

    assert "$0.00" in chart
    assert "Income minus expenses:" in chart
    assert "No income or expense records for March 2025." in " ".join(chart.split())


@pytest.mark.parametrize(
    ("income_error", "expense_error"),
    [
        ("Could not load income records. Please try again.", None),
        (None, "Could not load expenses. Please try again."),
    ],
    ids=["income-load-error", "expense-load-error"],
)
def test_database_loading_errors_hide_comparison_chart(
    client,
    test_db,
    monkeypatch,
    income_error,
    expense_error,
):
    """Display an unavailable state rather than incomplete comparison data."""
    monkeypatch.setattr(
        app_module,
        "load_entries",
        lambda year, month, monthly_savings: (
            [],
            income_error,
            [],
            expense_error,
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
    chart = _comparison_chart(response)

    assert "chart is unavailable" in chart
    assert 'class="income-expense-chart"' not in chart
