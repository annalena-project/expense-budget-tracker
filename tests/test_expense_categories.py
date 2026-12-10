"""Tests for expense category grouping, totals, and chart rendering."""

from decimal import Decimal

import app as app_module


# AI-assisted tests (GitHub Copilot) for SCRUM-55.
SELECTED_YEAR = 2025
SELECTED_MONTH = 3


def _insert_expense(test_db, amount, description, entry_date, category):
    """Insert an expense and return its database ID."""
    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s) RETURNING id",
                (amount, description, entry_date, category),
            )
            return cursor.fetchone()[0]


def _chart_section(response):
    """Return the expense category chart markup."""
    html = response.get_data(as_text=True)
    assert 'id="expense-category-heading"' in html
    return html.split('id="expense-category-heading"', 1)[1].split("</section>", 1)[0]


def test_expenses_group_and_total_by_category_for_selected_period(test_db):
    """Group and total multiple expenses, excluding other months and years."""
    _insert_expense(
        test_db,
        Decimal("12.35"),
        "First March food",
        "2025-03-05",
        "Food",
    )
    _insert_expense(
        test_db,
        Decimal("3.40"),
        "Second March food",
        "2025-03-20",
        "Food",
    )
    _insert_expense(
        test_db,
        Decimal("100.00"),
        "March housing",
        "2025-03-10",
        "Housing",
    )
    _insert_expense(
        test_db,
        Decimal("900.00"),
        "April food",
        "2025-04-01",
        "Food",
    )
    _insert_expense(
        test_db,
        Decimal("700.00"),
        "Other year housing",
        "2026-03-01",
        "Housing",
    )

    _, income_error, expenses, expense_error, _ = app_module.load_entries()
    assert income_error is None
    assert expense_error is None

    grouped = app_module.group_expenses_by_category(
        expenses,
        SELECTED_YEAR,
        SELECTED_MONTH,
    )
    totals = app_module.calculate_category_totals(
        expenses,
        SELECTED_YEAR,
        SELECTED_MONTH,
    )

    assert {expense["description"] for expense in grouped["Food"]} == {
        "First March food",
        "Second March food",
    }
    assert {expense["description"] for expense in grouped["Housing"]} == {
        "March housing",
    }
    assert totals["Food"] == Decimal("15.75")
    assert totals["Housing"] == Decimal("100.00")
    assert totals["Transportation"] == Decimal("0.00")
    assert totals["Shopping"] == Decimal("0.00")
    assert totals["Entertainment"] == Decimal("0.00")
    assert totals["Other"] == Decimal("0.00")


def test_chart_displays_selected_period_categories_and_amounts(client, test_db):
    """Render category names and totals from the selected period only."""
    _insert_expense(
        test_db,
        Decimal("18.50"),
        "March groceries",
        "2025-03-05",
        "Food",
    )
    _insert_expense(
        test_db,
        Decimal("800.00"),
        "March rent",
        "2025-03-10",
        "Housing",
    )
    _insert_expense(
        test_db,
        Decimal("500.00"),
        "April travel",
        "2025-04-01",
        "Transportation",
    )

    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    chart = _chart_section(response)

    assert response.status_code == 200
    assert 'class="expense-category-pie"' in chart
    assert "conic-gradient(" in chart
    assert "Food" in chart and "$18.50" in chart
    assert "Housing" in chart and "$800.00" in chart
    assert "Transportation" in chart and "$0.00" in chart
    assert "$500.00" not in chart


def test_chart_updates_after_expense_add_edit_and_delete(client, test_db):
    """Refresh chart totals after each expense mutation."""
    selected_period = "?budget_year=2025&budget_month=3"
    first_response = client.post(
        f"/add-expense{selected_period}",
        data={
            "amount": "10.00",
            "description": "First food",
            "date": "2025-03-05",
            "category": "Food",
        },
    )
    assert "$10.00" in _chart_section(first_response)

    second_response = client.post(
        f"/add-expense{selected_period}",
        data={
            "amount": "5.00",
            "description": "Second food",
            "date": "2025-03-06",
            "category": "Food",
        },
    )
    assert "$15.00" in _chart_section(second_response)

    with test_db() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM expense WHERE description = %s", ("First food",))
            first_expense_id = cursor.fetchone()[0]
            cursor.execute("SELECT id FROM expense WHERE description = %s", ("Second food",))
            second_expense_id = cursor.fetchone()[0]

    edit_response = client.post(
        f"/edit/expense/{first_expense_id}{selected_period}",
        data={
            "amount": "20.00",
            "description": "Updated shopping",
            "date": "2025-03-07",
            "category": "Shopping",
        },
    )
    edited_chart = _chart_section(edit_response)
    assert "Shopping" in edited_chart and "$20.00" in edited_chart
    assert "Food" in edited_chart and "$5.00" in edited_chart

    delete_response = client.post(
        f"/delete/expense/{second_expense_id}{selected_period}",
        follow_redirects=True,
    )
    deleted_chart = _chart_section(delete_response)
    assert "Shopping" in deleted_chart and "$20.00" in deleted_chart
    assert "Food" in deleted_chart and "$0.00" in deleted_chart

    final_delete_response = client.post(
        f"/delete/expense/{first_expense_id}{selected_period}",
        follow_redirects=True,
    )
    final_chart = _chart_section(final_delete_response)
    assert "No expense records for March 2025." in " ".join(final_chart.split())
    assert 'class="expense-category-pie"' not in final_chart


def test_empty_expenses_show_chart_empty_state(client, test_db):
    """Show an explicit empty-period message instead of an empty pie chart."""
    response = client.get(
        "/",
        query_string={
            "budget_year": str(SELECTED_YEAR),
            "budget_month": str(SELECTED_MONTH),
        },
    )
    chart = _chart_section(response)

    assert "No expense records for March 2025." in " ".join(chart.split())
    assert 'class="expense-category-pie"' not in chart


def test_expense_loading_error_hides_chart_data(client, test_db, monkeypatch):
    """Show the chart error state without displaying stale or empty data."""
    monkeypatch.setattr(
        app_module,
        "load_entries",
        lambda year, month, monthly_savings: (
            [],
            None,
            [],
            "Could not load expenses. Please try again.",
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
    chart = _chart_section(response)

    assert "Category chart is unavailable" in chart
    assert "No expense records for March 2025." not in chart
    assert 'class="expense-category-pie"' not in chart
