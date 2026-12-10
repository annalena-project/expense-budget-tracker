CREATE TABLE income (
    id SERIAL PRIMARY KEY,
    amount NUMERIC(10, 2) NOT NULL,
    description TEXT NOT NULL,
    date DATE NOT NULL
);

CREATE TABLE expense (
    id SERIAL PRIMARY KEY,
    amount NUMERIC(10, 2) NOT NULL,
    description TEXT NOT NULL,
    date DATE NOT NULL,
    category TEXT NOT NULL
);

-- AI-assisted SQL (GitHub Copilot) for SCRUM-38: create monthly budgets.
CREATE TABLE IF NOT EXISTS monthly_budgets (
    id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    CONSTRAINT monthly_budgets_month_range CHECK (month BETWEEN 1 AND 12),
    CONSTRAINT monthly_budgets_year_positive CHECK (year > 0),
    CONSTRAINT monthly_budgets_amount_positive CHECK (amount > 0),
    CONSTRAINT monthly_budgets_year_month_unique UNIQUE (year, month)
);

-- AI-assisted SQL (GitHub Copilot) for SCRUM-46: create savings goals.
CREATE TABLE IF NOT EXISTS savings_goals (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    target_amount NUMERIC(10, 2) NOT NULL,
    target_date DATE NOT NULL,
    CONSTRAINT savings_goals_target_amount_positive CHECK (target_amount > 0)
);

-- AI-assisted SQL (GitHub Copilot) for SCRUM-50: create savings contributions.
CREATE TABLE IF NOT EXISTS savings_contributions (
    id SERIAL PRIMARY KEY,
    goal_id INTEGER NOT NULL REFERENCES savings_goals(id),
    amount NUMERIC(10, 2) NOT NULL,
    date DATE NOT NULL,
    CONSTRAINT savings_contributions_amount_positive CHECK (amount > 0)
);
