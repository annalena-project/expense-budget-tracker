-- AI-assisted SQL (GitHub Copilot) for SCRUM-50: create savings contributions.
CREATE TABLE IF NOT EXISTS savings_contributions (
    id SERIAL PRIMARY KEY,
    goal_id INTEGER NOT NULL REFERENCES savings_goals(id),
    amount NUMERIC(10, 2) NOT NULL,
    date DATE NOT NULL,
    CONSTRAINT savings_contributions_amount_positive CHECK (amount > 0)
);
