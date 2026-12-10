-- AI-assisted SQL (GitHub Copilot) for SCRUM-46: create savings goals.
CREATE TABLE IF NOT EXISTS savings_goals (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    target_amount NUMERIC(10, 2) NOT NULL,
    target_date DATE NOT NULL,
    CONSTRAINT savings_goals_target_amount_positive CHECK (target_amount > 0)
);
