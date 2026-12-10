import calendar
import os
from datetime import datetime
from decimal import Decimal, InvalidOperation

import psycopg
from dotenv import load_dotenv

from db import get_db_connection
from flask import Flask
from flask import abort, flash, redirect, render_template, request, url_for

load_dotenv()

# Create the Flask application and a temporary in-memory list for income entries.
app = Flask(__name__)
# AI-assisted configuration change for SCRUM-90.
secret_key = os.getenv("FLASK_SECRET_KEY")
if not secret_key or not secret_key.strip():
    raise RuntimeError("Missing required configuration: FLASK_SECRET_KEY.")
app.secret_key = secret_key
income_entries = []
expense_entries = []
expense_categories = [
    "Food",
    "Housing",
    "Transportation",
    "Shopping",
    "Entertainment",
    "Other",
]
EXPENSE_CATEGORY_COLORS = {
    "Food": "#1d6848",
    "Housing": "#57906d",
    "Transportation": "#579a9b",
    "Shopping": "#d3a33c",
    "Entertainment": "#cf6c62",
    "Other": "#7e8982",
}
MONTH_OPTIONS = tuple(
    (month_number, calendar.month_name[month_number])
    for month_number in range(1, 13)
)


def load_entries(year=None, month=None, monthly_savings=Decimal("0.00")):
    """Load records and calculate totals for an optional selected month."""
    income_entries = []
    expense_entries = []
    income_load_error = None
    expense_load_error = None
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "SELECT id, amount, description, date FROM income "
                "ORDER BY date DESC, id DESC"
            )
            income_entries = [
                {
                    "id": row[0],
                    "amount": row[1],
                    "description": row[2],
                    "date": row[3],
                }
                for row in cursor.fetchall()
            ]
        except psycopg.Error:
            app.logger.exception("Database error while loading income.")
            income_load_error = "Could not load income records. Please try again."
            try:
                connection.rollback()
            except psycopg.Error:
                app.logger.exception("Database error while resetting income query.")

        try:
            cursor.execute(
                "SELECT id, amount, description, date, category FROM expense "
                "ORDER BY date DESC, id DESC"
            )
            expense_entries = [
                {
                    "id": row[0],
                    "amount": row[1],
                    "description": row[2],
                    "date": row[3],
                    "category": row[4],
                }
                for row in cursor.fetchall()
            ]
        except psycopg.Error:
            app.logger.exception("Database error while loading expenses.")
            expense_load_error = "Could not load expenses. Please try again."
            try:
                connection.rollback()
            except psycopg.Error:
                app.logger.exception("Database error while resetting expense query.")
    except psycopg.Error:
        app.logger.exception("Database error while connecting to load records.")
        income_load_error = "Could not load income records. Please try again."
        expense_load_error = "Could not load expenses. Please try again."
    finally:
        try:
            if cursor is not None:
                cursor.close()
        except psycopg.Error:
            app.logger.exception("Database error while closing records cursor.")
        finally:
            if connection is not None:
                try:
                    connection.close()
                except psycopg.Error:
                    app.logger.exception("Database error while closing records connection.")

    if year is not None and month is not None:
        # AI-assisted code (GitHub Copilot) for SCRUM-40.
        income_entries = [
            entry
            for entry in income_entries
            if entry["date"].year == year and entry["date"].month == month
        ]
        expense_entries = [
            entry
            for entry in expense_entries
            if entry["date"].year == year and entry["date"].month == month
        ]

    totals = None
    if (
        not income_load_error
        and not expense_load_error
        and monthly_savings is not None
    ):
        total_income = sum(
            (Decimal(str(entry["amount"])) for entry in income_entries),
            Decimal("0.00"),
        )
        total_expenses = sum(
            (Decimal(str(entry["amount"])) for entry in expense_entries),
            Decimal("0.00"),
        )
        # AI-assisted code (GitHub Copilot) for SCRUM-61.
        income_expense_difference = total_income - total_expenses
        balance = total_income - total_expenses - Decimal(str(monthly_savings))
        totals = {
            "income": f"${total_income:,.2f}",
            "expenses": f"${total_expenses:,.2f}",
            "balance": f"${balance:,.2f}",
        }
        if year is not None and month is not None:
            totals["income_expense_difference"] = (
                f"${income_expense_difference:,.2f}"
            )
            # AI-assisted chart data (GitHub Copilot) for SCRUM-62.
            totals["income_expense_chart"] = {
                "income": total_income,
                "expenses": total_expenses,
                "maximum": max(total_income, total_expenses),
            }

    return income_entries, income_load_error, expense_entries, expense_load_error, totals


# AI-assisted code (GitHub Copilot) for SCRUM-52.
def group_expenses_by_category(expense_records, year, month):
    """Group expense records for a selected month and year by category."""
    grouped_expenses = {category: [] for category in expense_categories}

    for expense in expense_records:
        expense_date = expense["date"]
        if expense_date.year != year or expense_date.month != month:
            continue
        grouped_expenses.setdefault(expense["category"], []).append(expense)

    return grouped_expenses


# AI-assisted code (GitHub Copilot) for SCRUM-53.
def calculate_category_totals(expense_records, year, month):
    """Calculate selected-month spending totals by expense category."""
    grouped_expenses = group_expenses_by_category(expense_records, year, month)
    return {
        category: sum(
            (Decimal(str(expense["amount"])) for expense in category_expenses),
            Decimal("0.00"),
        )
        for category, category_expenses in grouped_expenses.items()
    }


# AI-assisted code (GitHub Copilot) for SCRUM-56.
def calculate_monthly_expense_totals(expense_records, selected_year):
    """Calculate expense totals for each month in the selected year."""
    monthly_totals = {
        month_number: Decimal("0.00")
        for month_number, _ in MONTH_OPTIONS
    }

    for expense in expense_records:
        expense_date = expense["date"]
        if expense_date.year == selected_year:
            monthly_totals[expense_date.month] += Decimal(str(expense["amount"]))

    return monthly_totals


# AI-assisted code (GitHub Copilot) for SCRUM-57.
def load_monthly_expense_data(selected_year):
    """Load and organize expense totals for all months in the selected year."""
    connection = None
    cursor = None
    year_start = datetime(selected_year, 1, 1).date()
    next_year_start = datetime(selected_year + 1, 1, 1).date()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT amount, date FROM expense "
            "WHERE date >= %s AND date < %s ORDER BY date ASC",
            (year_start, next_year_start),
        )
        expense_records = [
            {"amount": row[0], "date": row[1]}
            for row in cursor.fetchall()
        ]
        monthly_totals = calculate_monthly_expense_totals(
            expense_records,
            selected_year,
        )
        monthly_expenses = [
            {
                "month": month_name,
                "total": monthly_totals[month_number],
            }
            for month_number, month_name in MONTH_OPTIONS
        ]
        return monthly_expenses, None
    except psycopg.Error:
        app.logger.exception("Database error while loading yearly expense records.")
        if connection is not None:
            try:
                connection.rollback()
            except psycopg.Error:
                app.logger.exception("Database error while rolling back yearly expenses query.")
        return None, "Could not load expenses for the selected year. Please try again."
    finally:
        try:
            if cursor is not None:
                cursor.close()
        except psycopg.Error:
            app.logger.exception("Database error while closing yearly expenses cursor.")
        finally:
            if connection is not None:
                try:
                    connection.close()
                except psycopg.Error:
                    app.logger.exception("Database error while closing yearly expenses connection.")


# AI-assisted code (GitHub Copilot) for SCRUM-54.
def build_expense_category_chart(expense_records, year, month):
    """Prepare selected-period category totals for the pie chart."""
    category_totals = calculate_category_totals(expense_records, year, month)
    total_spending = sum(category_totals.values(), Decimal("0.00"))
    categories = [
        {
            "name": category,
            "amount": amount,
            "color": EXPENSE_CATEGORY_COLORS.get(category, "#7e8982"),
        }
        for category, amount in category_totals.items()
    ]

    if total_spending <= 0:
        return {"has_expenses": False, "categories": [], "gradient": ""}

    slices = []
    cumulative_amount = Decimal("0.00")
    for category in categories:
        if category["amount"] <= 0:
            continue
        start_percent = cumulative_amount * 100 / total_spending
        cumulative_amount += category["amount"]
        end_percent = cumulative_amount * 100 / total_spending
        slices.append(
            f'{category["color"]} {start_percent:.4f}% {end_percent:.4f}%'
        )

    return {
        "has_expenses": True,
        "categories": categories,
        "gradient": f"conic-gradient({', '.join(slices)})",
    }


# AI-assisted code (GitHub Copilot) for SCRUM-50.
def load_monthly_savings(year, month):
    """Load contribution totals for a selected month and year."""
    connection = None
    cursor = None
    month_start = datetime(year, month, 1).date()
    next_month = datetime(
        year + (month // 12),
        (month % 12) + 1,
        1,
    ).date()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM savings_contributions "
            "WHERE date >= %s AND date < %s",
            (month_start, next_month),
        )
        return Decimal(str(cursor.fetchone()[0])), None
    except psycopg.Error:
        app.logger.exception("Database error while loading monthly savings contributions.")
        if connection is not None:
            try:
                connection.rollback()
            except psycopg.Error:
                app.logger.exception(
                    "Database error while rolling back monthly savings query."
                )
        return None, "Could not load savings contributions. Please try again."
    finally:
        try:
            if cursor is not None:
                cursor.close()
        except psycopg.Error:
            app.logger.exception("Database error while closing monthly savings cursor.")
        finally:
            if connection is not None:
                try:
                    connection.close()
                except psycopg.Error:
                    app.logger.exception(
                        "Database error while closing monthly savings connection."
                    )


# AI-assisted code (GitHub Copilot) for SCRUM-47 and SCRUM-50.
def load_savings_goals():
    """Load savings goals with progress calculated from their contributions."""
    savings_goals = []
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT goals.id, goals.name, goals.target_amount, goals.target_date, "
            "COALESCE(SUM(contributions.amount), 0) "
            "FROM savings_goals AS goals "
            "LEFT JOIN savings_contributions AS contributions "
            "ON contributions.goal_id = goals.id "
            "GROUP BY goals.id, goals.name, goals.target_amount, goals.target_date "
            "ORDER BY goals.id DESC"
        )
        for row in cursor.fetchall():
            target_amount = Decimal(str(row[2]))
            saved_amount = Decimal(str(row[4]))
            savings_goals.append(
                {
                    "id": row[0],
                    "name": row[1],
                    "target_amount": target_amount,
                    "target_date": row[3],
                    "saved_amount": saved_amount,
                    "progress": int(saved_amount / target_amount * 100),
                }
            )
    except psycopg.Error:
        app.logger.exception("Database error while loading savings goals.")
        if connection is not None:
            try:
                connection.rollback()
            except psycopg.Error:
                app.logger.exception("Database error while rolling back savings goals query.")
        return [], "Could not load savings goals. Please try again."
    finally:
        try:
            if cursor is not None:
                cursor.close()
        except psycopg.Error:
            app.logger.exception("Database error while closing savings goals cursor.")
        finally:
            if connection is not None:
                try:
                    connection.close()
                except psycopg.Error:
                    app.logger.exception("Database error while closing savings goals connection.")

    return savings_goals, None


# AI-assisted code (GitHub Copilot) for SCRUM-94.
def get_selected_period():
    """Validate the selected month and year, defaulting to the current period."""
    current_date = datetime.now()
    default_period = (current_date.year, current_date.month)
    year_value = request.args.get("budget_year")
    month_value = request.args.get("budget_month")

    if year_value is None and month_value is None:
        return default_period[0], default_period[1], None
    if year_value is None or month_value is None:
        return default_period[0], default_period[1], "Choose both a month and year."
    if not year_value.isdecimal():
        return default_period[0], default_period[1], "Year must be a whole number from 2000 to 2100."
    if not month_value.isdecimal():
        return default_period[0], default_period[1], "Month must be a whole number from 1 to 12."

    try:
        year = int(year_value)
        month = int(month_value)
    except ValueError:
        return default_period[0], default_period[1], "Enter a valid month and year."

    if not 2000 <= year <= 2100:
        return default_period[0], default_period[1], "Year must be between 2000 and 2100."
    if not 1 <= month <= 12:
        return default_period[0], default_period[1], "Month must be between 1 and 12."

    return year, month, None


@app.route("/savings-goals", methods=["POST"])
def create_savings_goal():
    """Validate and save a savings goal."""
    selected_year, selected_month, period_error = get_selected_period()
    if period_error:
        flash(period_error, "error")

    goal_name = request.form.get("goal_name", "").strip()
    amount_value = request.form.get("target_amount", "").strip()
    target_date_value = request.form.get("target_date", "").strip()
    errors = []

    if not goal_name:
        errors.append("Enter a goal name.")

    amount = None
    try:
        amount = Decimal(amount_value)
        if not amount.is_finite() or amount <= 0:
            errors.append("Enter a target amount greater than zero.")
        # AI-assisted validation for SCRUM-90.
        elif amount.as_tuple().exponent < -2:
            errors.append(
                "Enter a target amount with no more than two decimal places."
            )
    except InvalidOperation:
        errors.append("Enter a valid target amount.")

    try:
        target_date = datetime.strptime(target_date_value, "%Y-%m-%d").date()
    except ValueError:
        errors.append("Enter a valid target date.")

    if errors:
        for error in errors:
            flash(error, "error")
    else:
        connection = None
        cursor = None
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute(
                "INSERT INTO savings_goals (name, target_amount, target_date) "
                "VALUES (%s, %s, %s)",
                (goal_name, amount, target_date),
            )
            connection.commit()
            flash("Savings goal created successfully.", "success")
        except psycopg.Error:
            app.logger.exception("Database error while saving a savings goal.")
            if connection is not None:
                try:
                    connection.rollback()
                except psycopg.Error:
                    app.logger.exception("Database error while rolling back savings goal.")
            flash("Could not save the savings goal. Please try again.", "error")
        finally:
            try:
                if cursor is not None:
                    cursor.close()
            except psycopg.Error:
                app.logger.exception("Database error while closing savings goal cursor.")
            finally:
                if connection is not None:
                    try:
                        connection.close()
                    except psycopg.Error:
                        app.logger.exception("Database error while closing savings goal connection.")

    return redirect(
        url_for(
            "home",
            budget_year=selected_year,
            budget_month=selected_month,
        )
    )


# AI-assisted code (GitHub Copilot) for SCRUM-49.
@app.route("/savings-contributions", methods=["POST"])
def add_savings_contribution():
    """Validate and save a contribution to an existing savings goal."""
    selected_year, selected_month, period_error = get_selected_period()
    if period_error:
        flash(period_error, "error")

    goal_id_value = request.form.get("goal_id", "").strip()
    amount_value = request.form.get("amount", "").strip()
    contribution_date_value = request.form.get("date", "").strip()
    errors = []

    goal_id = None
    if not goal_id_value.isdecimal():
        errors.append("Choose a valid savings goal.")
    else:
        try:
            goal_id = int(goal_id_value)
        except ValueError:
            errors.append("Choose a valid savings goal.")

    amount = None
    try:
        amount = Decimal(amount_value)
        if not amount.is_finite():
            errors.append("Enter a finite contribution amount.")
        elif amount <= 0:
            errors.append("Enter a contribution amount greater than zero.")
        elif amount.as_tuple().exponent < -2:
            errors.append("Enter a contribution amount with no more than two decimal places.")
    except InvalidOperation:
        errors.append("Enter a valid contribution amount.")

    try:
        contribution_date = datetime.strptime(
            contribution_date_value,
            "%Y-%m-%d",
        ).date()
    except ValueError:
        errors.append("Enter a valid contribution date.")

    if errors:
        for error in errors:
            flash(error, "error")
    else:
        connection = None
        cursor = None
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id FROM savings_goals WHERE id = %s",
                (goal_id,),
            )
            if cursor.fetchone() is None:
                connection.rollback()
                flash("Choose an existing savings goal.", "error")
            else:
                cursor.execute(
                    "INSERT INTO savings_contributions (goal_id, amount, date) "
                    "VALUES (%s, %s, %s)",
                    (goal_id, amount, contribution_date),
                )
                connection.commit()
                flash(
                    f"Savings contribution of ${amount:.2f} added successfully.",
                    "success",
                )
        except psycopg.Error:
            app.logger.exception("Database error while saving a savings contribution.")
            if connection is not None:
                try:
                    connection.rollback()
                except psycopg.Error:
                    app.logger.exception(
                        "Database error while rolling back savings contribution."
                    )
            flash("Could not save the savings contribution. Please try again.", "error")
        finally:
            try:
                if cursor is not None:
                    cursor.close()
            except psycopg.Error:
                app.logger.exception(
                    "Database error while closing savings contribution cursor."
                )
            finally:
                if connection is not None:
                    try:
                        connection.close()
                    except psycopg.Error:
                        app.logger.exception(
                            "Database error while closing savings contribution connection."
                        )

    return redirect(
        url_for(
            "home",
            budget_year=selected_year,
            budget_month=selected_month,
        )
    )


# Show the form on GET requests and process it when it is submitted with POST.
@app.route("/", methods=["GET", "POST"])
def home():
    """Display PostgreSQL records and process income form submissions."""
    # AI-assisted code (GitHub Copilot) for SCRUM-94.
    selected_year, selected_month, period_error = get_selected_period()
    if period_error:
        flash(period_error, "error")

    errors = []
    confirmation = None
    form_values = {"amount": "", "description": "", "date": ""}

    if request.method == "POST":
        form_values = {
            "amount": request.form.get("amount", "").strip(),
            "description": request.form.get("description", "").strip(),
            "date": request.form.get("date", "").strip(),
        }

        try:
            amount = Decimal(form_values["amount"])
            if not amount.is_finite() or amount <= 0:
                errors.append("Enter an income amount greater than zero.")
            # AI-assisted validation for SCRUM-90.
            elif amount.as_tuple().exponent < -2:
                errors.append(
                    "Enter an income amount with no more than two decimal places."
                )
        except InvalidOperation:
            errors.append("Enter a valid income amount.")

        if not form_values["description"]:
            errors.append("Enter a description.")

        try:
            income_date = datetime.strptime(form_values["date"], "%Y-%m-%d").date()
        except ValueError:
            errors.append("Enter a valid date.")

        if not errors:
            connection = None
            cursor = None
            try:
                connection = get_db_connection()
                cursor = connection.cursor()
                cursor.execute(
                    "INSERT INTO income (amount, description, date) VALUES (%s, %s, %s)",
                    (amount, form_values["description"], income_date),
                )
                connection.commit()
                confirmation = f"Income of ${amount:.2f} was added successfully."
            except psycopg.Error:
                app.logger.exception("Database error while saving income.")
                errors.append("Could not save income. Please try again.")
                if connection is not None:
                    try:
                        connection.rollback()
                    except psycopg.Error:
                        app.logger.exception("Database error while rolling back income insert.")
            finally:
                try:
                    if cursor is not None:
                        cursor.close()
                except psycopg.Error:
                    app.logger.exception("Database error while closing income cursor.")
                finally:
                    if connection is not None:
                        try:
                            connection.close()
                        except psycopg.Error:
                            app.logger.exception("Database error while closing income connection.")

    monthly_savings, monthly_savings_error = load_monthly_savings(
        selected_year,
        selected_month,
    )
    if monthly_savings_error:
        flash(monthly_savings_error, "error")

    income_entries, income_load_error, expense_entries, expense_load_error, totals = load_entries(
        selected_year,
        selected_month,
        monthly_savings,
    )
    expense_category_chart = None
    if not expense_load_error:
        expense_category_chart = build_expense_category_chart(
            expense_entries,
            selected_year,
            selected_month,
        )
    monthly_expenses, monthly_expenses_error = load_monthly_expense_data(selected_year)
    savings_goals, savings_goals_error = load_savings_goals()
    if savings_goals_error:
        flash(savings_goals_error, "error")

    return render_template(
        "index.html",
        errors=errors,
        confirmation=confirmation,
        form_values=form_values,
        income_entries=income_entries,
        income_load_error=income_load_error,
        expense_load_error=expense_load_error,
        expense_category_chart=expense_category_chart,
        monthly_expenses=monthly_expenses,
        monthly_expenses_error=monthly_expenses_error,
        totals=totals,
        monthly_savings=monthly_savings,
        expense_errors=[],
        expense_confirmation=None,
        expense_form_values={"amount": "", "description": "", "date": "", "category": ""},
        expense_entries=expense_entries,
        expense_categories=expense_categories,
        month_options=MONTH_OPTIONS,
        selected_year=selected_year,
        selected_month=selected_month,
        savings_goals=savings_goals,
    )


@app.route("/add-expense", methods=["POST"])
def add_expense():
    """Validate an expense form submission and save it temporarily."""
    # AI-assisted code (GitHub Copilot) for SCRUM-94.
    selected_year, selected_month, period_error = get_selected_period()
    if period_error:
        flash(period_error, "error")

    errors = []
    confirmation = None
    form_values = {
        "amount": request.form.get("amount", "").strip(),
        "description": request.form.get("description", "").strip(),
        "date": request.form.get("date", "").strip(),
        "category": request.form.get("category", "").strip(),
    }

    try:
        amount = Decimal(form_values["amount"])
        if not amount.is_finite() or amount <= 0:
            errors.append("Enter an expense amount greater than zero.")
        # AI-assisted validation for SCRUM-90.
        elif amount.as_tuple().exponent < -2:
            errors.append(
                "Enter an expense amount with no more than two decimal places."
            )
    except InvalidOperation:
        errors.append("Enter a valid expense amount.")

    if not form_values["description"]:
        errors.append("Enter a description.")

    try:
        expense_date = datetime.strptime(form_values["date"], "%Y-%m-%d").date()
    except ValueError:
        errors.append("Enter a valid date.")

    if form_values["category"] not in expense_categories:
        errors.append("Choose a valid expense category.")

    if not errors:
        connection = None
        cursor = None
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute(
                "INSERT INTO expense (amount, description, date, category) "
                "VALUES (%s, %s, %s, %s)",
                (
                    amount,
                    form_values["description"],
                    expense_date,
                    form_values["category"],
                ),
            )
            connection.commit()
            confirmation = f"Expense of ${amount:.2f} was added successfully."
        except psycopg.Error:
            app.logger.exception("Database error while saving expense.")
            errors.append("Could not save expense. Please try again.")
            if connection is not None:
                try:
                    connection.rollback()
                except psycopg.Error:
                    app.logger.exception("Database error while rolling back expense insert.")
        finally:
            try:
                if cursor is not None:
                    cursor.close()
            except psycopg.Error:
                app.logger.exception("Database error while closing expense cursor.")
            finally:
                if connection is not None:
                    try:
                        connection.close()
                    except psycopg.Error:
                        app.logger.exception("Database error while closing expense connection.")

    monthly_savings, monthly_savings_error = load_monthly_savings(
        selected_year,
        selected_month,
    )
    if monthly_savings_error:
        flash(monthly_savings_error, "error")

    income_entries, income_load_error, expense_entries, expense_load_error, totals = load_entries(
        selected_year,
        selected_month,
        monthly_savings,
    )
    expense_category_chart = None
    if not expense_load_error:
        expense_category_chart = build_expense_category_chart(
            expense_entries,
            selected_year,
            selected_month,
        )
    monthly_expenses, monthly_expenses_error = load_monthly_expense_data(selected_year)
    savings_goals, savings_goals_error = load_savings_goals()
    if savings_goals_error:
        flash(savings_goals_error, "error")

    return render_template(
        "index.html",
        errors=[],
        confirmation=None,
        form_values={"amount": "", "description": "", "date": ""},
        income_entries=income_entries,
        income_load_error=income_load_error,
        expense_errors=errors,
        expense_confirmation=confirmation,
        expense_form_values=form_values,
        expense_entries=expense_entries,
        expense_load_error=expense_load_error,
        expense_category_chart=expense_category_chart,
        monthly_expenses=monthly_expenses,
        monthly_expenses_error=monthly_expenses_error,
        totals=totals,
        monthly_savings=monthly_savings,
        expense_categories=expense_categories,
        month_options=MONTH_OPTIONS,
        selected_year=selected_year,
        selected_month=selected_month,
        savings_goals=savings_goals,
    )


@app.route("/edit/<entry_type>/<int:entry_id>", methods=["GET", "POST"])
def edit_entry(entry_type, entry_id):
    """Load an income or expense record and save valid edits."""
    # AI-assisted code (GitHub Copilot) for SCRUM-94.
    selected_year, selected_month, period_error = get_selected_period()
    if period_error:
        flash(period_error, "error")

    if entry_type == "income":
        select_sql = "SELECT id, amount, description, date FROM income WHERE id = %s"
        update_sql = (
            "UPDATE income SET amount = %s, description = %s, date = %s WHERE id = %s"
        )
    elif entry_type == "expense":
        select_sql = (
            "SELECT id, amount, description, date, category FROM expense WHERE id = %s"
        )
        update_sql = (
            "UPDATE expense SET amount = %s, description = %s, date = %s, "
            "category = %s WHERE id = %s"
        )
    else:
        abort(404)

    entry = None
    errors = []
    load_error = None
    confirmation = None
    form_values = {"amount": "", "description": "", "date": "", "category": ""}
    loading_entry = True
    connection = None
    cursor = None

    if request.method == "POST":
        form_values = {
            "amount": request.form.get("amount", "").strip(),
            "description": request.form.get("description", "").strip(),
            "date": request.form.get("date", "").strip(),
            "category": request.form.get("category", "").strip(),
        }

    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(select_sql, (entry_id,))
        row = cursor.fetchone()
        if row is None:
            abort(404)

        entry = {
            "id": row[0],
            "amount": row[1],
            "description": row[2],
            "date": row[3],
        }
        if entry_type == "expense":
            entry["category"] = row[4]

        loading_entry = False
        if request.method == "GET":
            form_values = {
                "amount": str(entry["amount"]),
                "description": entry["description"],
                "date": str(entry["date"]),
                "category": entry.get("category", ""),
            }
        else:
            try:
                amount = Decimal(form_values["amount"])
                if not amount.is_finite() or amount <= 0:
                    errors.append(f"Enter an {entry_type} amount greater than zero.")
                # AI-assisted validation for SCRUM-90.
                elif amount.as_tuple().exponent < -2:
                    errors.append(
                        f"Enter an {entry_type} amount with no more than "
                        "two decimal places."
                    )
            except InvalidOperation:
                errors.append(f"Enter a valid {entry_type} amount.")

            if not form_values["description"]:
                errors.append("Enter a description.")

            try:
                entry_date = datetime.strptime(form_values["date"], "%Y-%m-%d").date()
            except ValueError:
                errors.append("Enter a valid date.")

            if entry_type == "expense" and form_values["category"] not in expense_categories:
                errors.append("Choose a valid expense category.")

            if not errors:
                if entry_type == "income":
                    cursor.execute(
                        update_sql,
                        (
                            amount,
                            form_values["description"],
                            entry_date,
                            entry_id,
                        ),
                    )
                else:
                    cursor.execute(
                        update_sql,
                        (
                            amount,
                            form_values["description"],
                            entry_date,
                            form_values["category"],
                            entry_id,
                        ),
                    )

                if cursor.rowcount == 0:
                    abort(404)

                connection.commit()
                entry["amount"] = amount
                entry["description"] = form_values["description"]
                entry["date"] = entry_date
                if entry_type == "expense":
                    entry["category"] = form_values["category"]
                confirmation = f"{entry_type.title()} entry updated successfully."
    except psycopg.Error:
        app.logger.exception("Database error while editing %s entry %s.", entry_type, entry_id)
        if connection is not None:
            try:
                connection.rollback()
            except psycopg.Error:
                app.logger.exception("Database error while rolling back edit.")
        if loading_entry:
            load_error = "Could not load this entry for editing. Please try again."
        else:
            errors.append("Could not save changes. Please try again.")
    finally:
        try:
            if cursor is not None:
                cursor.close()
        except psycopg.Error:
            app.logger.exception("Database error while closing edit cursor.")
        finally:
            if connection is not None:
                try:
                    connection.close()
                except psycopg.Error:
                    app.logger.exception("Database error while closing edit connection.")

    monthly_savings, monthly_savings_error = load_monthly_savings(
        selected_year,
        selected_month,
    )
    if monthly_savings_error:
        flash(monthly_savings_error, "error")

    income_entries, income_load_error, expense_entries, expense_load_error, totals = load_entries(
        selected_year,
        selected_month,
        monthly_savings,
    )
    expense_category_chart = None
    if not expense_load_error:
        expense_category_chart = build_expense_category_chart(
            expense_entries,
            selected_year,
            selected_month,
        )
    monthly_expenses, monthly_expenses_error = load_monthly_expense_data(selected_year)
    savings_goals, savings_goals_error = load_savings_goals()
    if savings_goals_error:
        flash(savings_goals_error, "error")

    return render_template(
        "index.html",
        errors=[],
        confirmation=None,
        form_values={"amount": "", "description": "", "date": ""},
        income_entries=income_entries,
        income_load_error=income_load_error,
        expense_errors=[],
        expense_confirmation=None,
        expense_form_values={"amount": "", "description": "", "date": "", "category": ""},
        expense_entries=expense_entries,
        expense_load_error=expense_load_error,
        expense_category_chart=expense_category_chart,
        monthly_expenses=monthly_expenses,
        monthly_expenses_error=monthly_expenses_error,
        totals=totals,
        monthly_savings=monthly_savings,
        expense_categories=expense_categories,
        edit_entry=entry,
        edit_type=entry_type,
        edit_entry_id=entry_id,
        edit_errors=errors,
        edit_load_error=load_error,
        edit_confirmation=confirmation,
        edit_form_values=form_values,
        month_options=MONTH_OPTIONS,
        selected_year=selected_year,
        selected_month=selected_month,
        savings_goals=savings_goals,
    )


@app.route("/delete/<entry_type>/<int:entry_id>", methods=["POST"])
def delete_entry(entry_type, entry_id):
    """Delete one income or expense record from PostgreSQL."""
    # AI-assisted code (GitHub Copilot) for SCRUM-94.
    selected_year, selected_month, period_error = get_selected_period()
    if period_error:
        flash(period_error, "error")

    if entry_type == "income":
        delete_sql = "DELETE FROM income WHERE id = %s"
    elif entry_type == "expense":
        delete_sql = "DELETE FROM expense WHERE id = %s"
    else:
        abort(404)

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute(delete_sql, (entry_id,))
        if cursor.rowcount == 0:
            abort(404)

        connection.commit()
        flash(f"{entry_type.title()} entry deleted successfully.")
    except psycopg.Error:
        app.logger.exception("Database error while deleting %s entry %s.", entry_type, entry_id)
        if connection is not None:
            try:
                connection.rollback()
            except psycopg.Error:
                app.logger.exception("Database error while rolling back delete.")
        flash(f"Could not delete {entry_type}. Please try again.")
    finally:
        try:
            if cursor is not None:
                cursor.close()
        except psycopg.Error:
            app.logger.exception("Database error while closing delete cursor.")
        finally:
            if connection is not None:
                try:
                    connection.close()
                except psycopg.Error:
                    app.logger.exception("Database error while closing delete connection.")

    return redirect(
        url_for(
            "home",
            budget_year=selected_year,
            budget_month=selected_month,
        )
    )