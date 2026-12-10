"""Tests for yearly monthly-spending data and chart rendering."""

from decimal import Decimal

import app as app_module


# AI-assisted tests (GitHub Copilot) for SCRUM-59.
SELECTED_YEAR = 2025
SELECTED_MONTH = 3


def _insert_expense(test_db, amount, description, entry_date, category="Food"):
    """Insert an expense and return its database ID."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (amount, description, entry_date, category),
            )
            return cursor.fetchone()[0]


def _monthly_chart_section(response):
    """Return the monthly spending chart markup."""
    html = response.get_data(as_text=True)
    assert 'id="monthly-trends-heading"' in html
    return html.split('id="monthly-trends-heading"', 1)[1].split("</section>", 1)[0]


def test_monthly_totals_use_selected_year_and_decimal_values(test_db):
    """Calculate accurate totals for all months and exclude other years."""
    _insert_expense(
        test_db,
        Decimal("0.10"),
        "January expense one",
        "2025-01-03",
    )
    _insert_expense(
        test_db,
        Decimal("0.20"),
        "January expense two",
        "2025-01-20",
    )
    _insert_expense(
        test_db,
        Decimal("12.35"),
        "November expense",
        "2025-11-02",
    )
    _insert_expense(
        test_db,
        Decimal("500.00"),
        "Other year expense",
        "2026-01-01",
    )

    monthly_expenses, error = app_module.load_monthly_expense_data(SELECTED_YEAR)

    assert error is None
    assert [month["month"] for month in monthly_expenses] == [
        month_name for _, month_name in app_module.MONTH_OPTIONS
    ]
    assert monthly_expenses[0]["total"] == Decimal("0.30")
    assert monthly_expenses[1]["total"] == Decimal("0.00")
    assert monthly_expenses[10]["total"] == Decimal("12.35")
    assert monthly_expenses[11]["total"] == Decimal("0.00")
    assert all(isinstance(month["total"], Decimal) for month in monthly_expenses)


def test_monthly_chart_displays_year_totals_and_zero_months(client, test_db):
    """Display selected-year monthly amounts, including zero-spending months."""
    _insert_expense(
        test_db,
        Decimal("18.50"),
        "January expense",
        "2025-01-05",
    )
    _insert_expense(
        test_db,
        Decimal("7.25"),
        "January expense two",
        "2025-01-15",
    )
    _insert_expense(
        test_db,
        Decimal("40.00"),
        "July expense",
        "2025-07-12",
    )
    _insert_expense(
        test_db,
        Decimal("900.00"),
        "Other year expense",
        "2026-01-02",
    )

    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    chart = _monthly_chart_section(response)

    assert response.status_code == 200
    assert 'class="monthly-trends-chart"' in chart
    assert "January" in chart and "$25.75" in chart
    assert "February" in chart and "$0.00" in chart
    assert "July" in chart and "$40.00" in chart
    assert "December" in chart and "$0.00" in chart
    assert "$900.00" not in chart


def test_monthly_chart_updates_after_expense_add_edit_and_delete(client, test_db):
    """Refresh monthly amounts after expenses are added, edited, and deleted."""
    selected_period = "?budget_year=2025&budget_month=3"
    add_response = client.post(
        f"/add-expense{selected_period}",
        data={
            "amount": "10.25",
            "description": "January entry",
            "date": "2025-01-10",
            "category": "Food",
        },
    )
    add_chart = _monthly_chart_section(add_response)
    assert "January" in add_chart and "$10.25" in add_chart

    second_add_response = client.post(
        f"/add-expense{selected_period}",
        data={
            "amount": "20.00",
            "description": "October entry",
            "date": "2025-10-10",
            "category": "Housing",
        },
    )
    second_add_chart = _monthly_chart_section(second_add_response)
    assert "October" in second_add_chart and "$20.00" in second_add_chart

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM expense WHERE description = %s",
                ("October entry",),
            )
            second_expense_id = cursor.fetchone()[0]
            cursor.execute(
                "SELECT id FROM expense WHERE description = %s",
                ("January entry",),
            )
            first_expense_id = cursor.fetchone()[0]

    edit_response = client.post(
        f"/edit/expense/{first_expense_id}{selected_period}",
        data={
            "amount": "15.50",
            "description": "February entry",
            "date": "2025-02-10",
            "category": "Shopping",
        },
    )
    edited_chart = _monthly_chart_section(edit_response)
    assert "January" in edited_chart and "$0.00" in edited_chart
    assert "February" in edited_chart and "$15.50" in edited_chart
    assert "October" in edited_chart and "$20.00" in edited_chart

    delete_response = client.post(
        f"/delete/expense/{second_expense_id}{selected_period}",
        follow_redirects=True,
    )
    deleted_chart = _monthly_chart_section(delete_response)
    assert "October" in deleted_chart and "$0.00" in deleted_chart
    assert "February" in deleted_chart and "$15.50" in deleted_chart


def test_empty_selected_year_displays_no_expenses_message(client, test_db):
    """Display an empty-year message when there are no selected-year expenses."""
    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    chart = _monthly_chart_section(response)

    assert "No expense records for 2025." in " ".join(chart.split())
    assert 'class="monthly-trends-chart"' not in chart


def test_monthly_chart_displays_error_when_expenses_cannot_load(
    client,
    test_db,
    monkeypatch,
):
    """Show an error state instead of monthly totals when loading fails."""
    monkeypatch.setattr(
        app_module,
        "load_monthly_expense_data",
        lambda selected_year: (
            None,
            "Could not load expenses for the selected year. Please try again.",
        ),
    )

    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    chart = _monthly_chart_section(response)

    assert "Monthly spending data is unavailable for 2025." in chart
    assert "Could not load expenses for the selected year." in chart
    assert 'class="monthly-trends-chart"' not in chart
