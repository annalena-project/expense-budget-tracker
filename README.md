
# 💰 Expense & Budget Tracker
### Personal Finance & Analytics Web Application

**Project Status:** ✅ Development Completed | **Deployment:** Google Cloud Run | **Automated Tests:** 110 Passed

---

## 📖 Project Overview

Expense & Budget Tracker is a personal finance web application designed to help users manage their income, expenses, monthly budgets, and savings goals.

The application provides a financial dashboard where users can add, edit, delete, and view financial records, track savings progress, and analyze their spending through visual charts.

Financial information is stored in PostgreSQL, and the dashboard automatically updates calculations based on the selected month and year.

The application is built with Python, Flask, HTML, CSS, and PostgreSQL. It is containerized with Docker and deployed using Google Cloud Run and Cloud SQL.

The project was developed through three Agile sprints, covering MVP development, automated testing, CI/CD, additional features, security, and user experience improvements.

---

## 🎯 Project Objectives

The main objectives are to:

- Provide a simple way to record and manage income and expenses.
- Store financial information in a PostgreSQL database.
- Automatically calculate monthly budgets based on registered income.
- Help users understand their spending and available balance.
- Allow users to create savings goals and track their progress.
- Present financial information through visual charts.
- Create a professional and responsive financial dashboard.
- Implement automated testing and continuous integration.
- Automate cloud deployment through GitHub Actions.
- Follow professional software development practices.

---

## ✨ Application Features

### 💵 Income & Expense Management

- Add income and expense entries.
- Record amounts, descriptions, and dates.
- Organize expenses by category.
- Edit existing financial records.
- Delete unwanted entries.
- View saved records in separate tables.
- Store financial records in PostgreSQL.
- Automatically update financial calculations when records change.

### 📅 Monthly Budget Planning

- Select a specific month and year.
- Automatically calculate the monthly budget from registered income.
- Display expenses for the selected month.
- Compare available income with actual spending.
- Display the remaining balance after expenses and savings contributions.
- Automatically update the monthly budget when income records change.
- Avoid duplicate data entry by using registered income as the monthly budget.

### 🎯 Savings Goals

- Create multiple savings goals.
- Define a goal name, target amount, and target date.
- Record savings contributions.
- Track the total amount saved for each goal.
- Display savings progress through visual progress bars.
- Calculate total savings contributions for the selected month.
- Include monthly savings in the available balance calculation.

### 📊 Financial Dashboard & Analytics

The dashboard provides four financial summary cards:

- Monthly Budget
- Expenses
- Balance
- Monthly Savings

The application also includes:

- Expenses by Category pie chart.
- Monthly Spending Trends chart.
- Income vs. Expenses comparison chart.
- Automatic financial calculations.
- Month and year filtering.
- Responsive forms, charts, and transaction tables.

### 🎨 User Interface & Experience

- Professional green-and-white dashboard.
- Responsive two-column layout.
- Consistent spacing and typography.
- Clear financial summary cards.
- Organized forms and transaction tables.
- Consistent Edit and Delete buttons.
- Clear success and error messages.
- Responsive design for desktop and mobile devices.

---

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | HTML, CSS, Jinja2 | Dashboard, forms, charts, and tables |
| Backend | Python, Flask | Application logic and routes |
| Database | PostgreSQL | Store financial records and savings information |
| Database Driver | psycopg | Connect Flask to PostgreSQL |
| Production Server | Gunicorn | Run the application in production |
| Environment Configuration | python-dotenv | Manage local environment variables |
| Automated Testing | pytest | Test application functionality |
| Containerization | Docker | Package and run the application |
| Version Control | Git, GitHub | Branches, commits, and pull requests |
| CI/CD | GitHub Actions | Automated testing and deployment |
| Container Registry | Google Artifact Registry | Store Docker images |
| Cloud Deployment | Google Cloud Run | Host the application |
| Cloud Database | Google Cloud SQL | Host PostgreSQL |
| Security | Google Cloud Secret Manager | Manage sensitive credentials |
| Cloud Authentication | Workload Identity Federation | Secure GitHub Actions authentication |
| Project Management | Jira | Track stories, tasks, and sprint progress |
| Documentation | README, Confluence | Document technical and project work |
| AI Development Tools | GitHub Copilot, ChatGPT | Development, testing, and troubleshooting |

---

## 🏗️ Application Architecture

The application follows a frontend, backend, and database structure.

**Frontend (HTML, CSS, Jinja2)**  
Displays forms, financial records, savings goals, charts, and dashboard summaries.

⬇️

**Backend (Python / Flask)**  
Processes requests, validates input, performs CRUD operations, and calculates financial information.

⬇️

**Database (PostgreSQL)**  
Stores income, expenses, savings goals, and savings contributions.

### Cloud Architecture

The production application runs inside a Docker container on Google Cloud Run and connects to PostgreSQL hosted in Google Cloud SQL.

Google Cloud Secret Manager provides sensitive environment variables to the application.

GitHub Actions automatically tests, builds, and deploys the application.

### Project Structure

```text
expense-budget-tracker/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── migrations/
│   ├── 001_create_monthly_budgets.sql
│   ├── 002_create_savings_goals.sql
│   └── 003_create_savings_contributions.sql
│
├── screenshots/
│
├── templates/
│   └── index.html
│
├── tests/
│   ├── conftest.py
│   ├── schema.sql
│   └── Automated test files
│
├── app.py
├── db.py
├── Dockerfile
├── .dockerignore
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

### Main Application Files

| File | Purpose |
|---|---|
| `app.py` | Flask routes, input validation, financial calculations, and application logic |
| `db.py` | PostgreSQL connection configuration |
| `templates/index.html` | Dashboard layout, forms, charts, and responsive styling |
| `tests/` | Automated tests and test database configuration |
| `migrations/` | Database schema changes |
| `Dockerfile` | Container configuration |
| `.github/workflows/ci.yml` | Automated testing and deployment workflow |
| `requirements.txt` | Application dependencies |
| `requirements-dev.txt` | Development and testing dependencies |

---

## 🗄️ Database Design

The application uses PostgreSQL to store financial information.

### Active Database Tables

| Table | Purpose |
|---|---|
| `income` | Stores income amounts, descriptions, and dates |
| `expense` | Stores expense amounts, descriptions, dates, and categories |
| `savings_goals` | Stores goal names, target amounts, and target dates |
| `savings_contributions` | Stores contributions associated with savings goals |

Each savings contribution is connected to a savings goal through a foreign key.

Financial amounts are stored using PostgreSQL numeric data types and calculated using Python's `Decimal` type to maintain financial accuracy.

### Database Design Decision

The original monthly budget design included a separate monthly budget table.

During Sprint 3, this approach was simplified. The monthly budget is now automatically calculated from registered income.

This avoids duplicate data entry and provides a more consistent financial overview.

The original monthly budget migration remains in the repository as part of the development history but is not used by the final application.

---

## ⚙️ Installation & Local Setup

### Prerequisites

- Python 3.13
- PostgreSQL
- Git
- Docker Desktop (for container and automated test database setup)

### 1. Clone the Repository

```bash
git clone https://github.com/annalena-project/expense-budget-tracker.git
cd expense-budget-tracker
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a local PostgreSQL database named:

```text
expense_budget_tracker
```

The database can be created using pgAdmin or the PostgreSQL command-line tools.

Example using PostgreSQL:

```sql
CREATE DATABASE expense_budget_tracker;
```

Initialize the database using the schema provided in the repository:

```bash
psql -h localhost -p 5432 -U postgres -d expense_budget_tracker -v ON_ERROR_STOP=1 -f tests/schema.sql
```

The schema includes the tables required by the application.

If the PostgreSQL command-line tools are unavailable, the SQL file can also be executed using the pgAdmin Query Tool while connected to the correct database.

### 5. Configure Environment Variables

Create a `.env` file in the project directory.

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=expense_budget_tracker
DB_USER=postgres
DB_PASSWORD=your_local_database_password
FLASK_SECRET_KEY=your_generated_secret_key
```

Replace the placeholder values with your own local configuration.

A secure Flask secret key can be generated using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into the `FLASK_SECRET_KEY` environment variable.

**Security:** Never commit `.env` or real credentials to GitHub.

### 6. Run the Application

```bash
python -m flask --app app run
```

Open the application in your browser:

http://127.0.0.1:5000

The application should now display the financial dashboard and connect to the local PostgreSQL database.

---

## 🐳 Docker Containerization

The project includes a `Dockerfile` and `.dockerignore` to support containerized deployment.

The Docker image uses Python 3.13 and Gunicorn to run the Flask application.

### Build the Docker Image

```bash
docker build -t expense-budget-tracker .
```

### Run the Container

Make sure PostgreSQL is running and the `.env` file is configured.

```bash
docker run -d --rm --name expense-tracker-final -p 8080:8080 --env-file .env -e DB_HOST=host.docker.internal expense-budget-tracker
```

Open the application at:

http://localhost:8080

The `host.docker.internal` setting allows the container to connect to PostgreSQL running on the host computer in a supported Docker Desktop environment.

Other Docker environments may require a different database hostname or network configuration.

### View Container Logs

```bash
docker logs expense-tracker-final
```

### Stop the Container

```bash
docker stop expense-tracker-final
```

### Docker Verification

The final application was successfully built and started using Docker.

The following functionality was verified:

- Gunicorn startup.
- Application accessibility on port 8080.
- PostgreSQL database connection.
- Financial dashboard.
- Savings goals and financial summaries.
- Charts and transaction tables.
- Final responsive dashboard layout.

---

## 🧪 Automated Testing

The application uses pytest to verify functionality and prevent existing features from breaking when new functionality is introduced.

### Test Coverage

Automated tests cover:

- Income creation, editing, and deletion.
- Expense creation, editing, and deletion.
- Input validation.
- Financial calculations.
- Monthly budget calculations.
- Month and year selection.
- Savings goal creation.
- Savings contributions.
- Savings progress calculations.
- Expense category calculations.
- Monthly spending trends.
- Income and expense comparisons.
- Financial summary cards.
- Empty database results.
- Database error handling.
- Monetary input precision.

### 1. Install Testing Dependencies

```bash
python -m pip install -r requirements-dev.txt
```

### 2. Start the Test Database

The automated tests use a separate PostgreSQL database to avoid modifying application data.

Start the test database using Docker:

```bash
docker run --name expense-tracker-test-db -e POSTGRES_USER=test_user -e POSTGRES_PASSWORD=test_password -e POSTGRES_DB=expense_tracker_test -p 127.0.0.1:5433:5432 -d postgres:16
```

If the test database container already exists, start it using:

```bash
docker start expense-tracker-test-db
```

The credentials above are only used for the isolated local test database.

### 3. Initialize the Test Database

On Windows PowerShell:

```powershell
Get-Content tests/schema.sql -Raw | docker exec -i expense-tracker-test-db psql -U test_user -d expense_tracker_test -v ON_ERROR_STOP=1
```

On macOS or Linux:

```bash
docker exec -i expense-tracker-test-db psql -U test_user -d expense_tracker_test -v ON_ERROR_STOP=1 < tests/schema.sql
```

### 4. Run the Automated Tests

```bash
python -m pytest -v
```

For a shorter test summary:

```bash
python -m pytest -q
```

### Final Test Results

| Test Verification | Result |
|---|---|
| Automated tests | 110 passed |
| Failed tests | 0 |
| Local testing | Passed |
| GitHub Actions testing | Passed |
| Docker build | Passed |
| Docker runtime verification | Passed |
| Cloud deployment | Passed |

The final automated test suite was successfully verified during Sprint 3.

---

## 🔄 Continuous Integration & Continuous Deployment

The project uses GitHub Actions to automate testing and deployment.

The workflow is located in:

```text
.github/workflows/ci.yml
```

### Continuous Integration (CI)

Automated tests run when changes are pushed to GitHub or when a pull request is created.

The CI workflow:

1. Checks out the repository.
2. Configures Python 3.13.
3. Starts a PostgreSQL test database.
4. Installs application and testing dependencies.
5. Initializes the test database schema.
6. Runs the automated pytest test suite.
7. Reports the test results.

Required status checks help prevent changes from being merged into the main branch when tests fail.

### Continuous Deployment (CD)

Deployment runs after successful testing when changes are pushed to the `main` branch.

The deployment workflow:

1. Verifies that automated tests have passed.
2. Authenticates with Google Cloud using Workload Identity Federation.
3. Builds the Docker image.
4. Tags the image using the Git commit SHA.
5. Pushes the image to Google Artifact Registry.
6. Deploys the updated image to Google Cloud Run.

### CI/CD Workflow

```text
Feature Branch
      |
      v
Push Changes to GitHub
      |
      v
Automated Testing
      |
      v
Pull Request and Code Review
      |
      v
Merge into Main
      |
      v
Automated Testing
      |
      v
Docker Build
      |
      v
Google Artifact Registry
      |
      v
Google Cloud Run
```

### Deployment Safety

The deployment job depends on the automated testing job.

If automated tests fail, the deployment job cannot proceed.

During Sprint 2, a temporary failing test was introduced on a separate feature branch to verify that jobs depending on successful testing were skipped.

The temporary test and verification changes were removed after the check.

The deployment rollback process was also tested using Google Cloud Run revision management.

---

## ☁️ Google Cloud Deployment

The final application is deployed on Google Cloud Run with a PostgreSQL database hosted in Google Cloud SQL.

### Live Application

https://expense-budget-tracker-git-666317662633.us-central1.run.app

### Google Cloud Services

| Service | Purpose |
|---|---|
| Google Cloud Run | Hosts the containerized Flask application |
| Google Cloud SQL | Hosts the PostgreSQL database |
| Google Artifact Registry | Stores Docker images |
| Google Cloud Secret Manager | Stores sensitive application credentials |
| Workload Identity Federation | Provides secure authentication for GitHub Actions |

### Deployment Configuration

- Cloud Run service: `expense-budget-tracker-git`
- Region: `us-central1`
- Container port: `8080`
- Production server: Gunicorn
- Database: PostgreSQL
- Deployment method: GitHub Actions

### GitHub Actions Authentication

The deployment workflow uses Workload Identity Federation instead of storing a permanent Google Cloud service account key in GitHub.

The following GitHub repository variables are used:

```text
GCP_WORKLOAD_IDENTITY_PROVIDER
GCP_SERVICE_ACCOUNT
```

The deployment service account has permissions to publish container images and update the Cloud Run service.

### Production Environment Variables

The production application receives its configuration through Google Cloud Run.

| Environment Variable | Purpose |
|---|---|
| `DB_HOST` | PostgreSQL connection location |
| `DB_PORT` | PostgreSQL port |
| `DB_NAME` | Database name |
| `DB_USER` | Database username |
| `DB_PASSWORD` | Database password from Secret Manager |
| `FLASK_SECRET_KEY` | Flask secret key from Secret Manager |

Actual credential values are not included in the documentation.

### Deployment Commands

The GitHub Actions workflow builds the Docker image:

```bash
docker build -t expense-budget-tracker:COMMIT_SHA .
```

Docker authentication is configured for Artifact Registry:

```bash
gcloud auth configure-docker us-central1-docker.pkg.dev --quiet
```

The image is tagged and pushed to Artifact Registry:

```bash
docker tag expense-budget-tracker:COMMIT_SHA ARTIFACT_REGISTRY_IMAGE:COMMIT_SHA

docker push ARTIFACT_REGISTRY_IMAGE:COMMIT_SHA
```

The Cloud Run service is updated using:

```bash
gcloud run services update expense-budget-tracker-git \
  --image ARTIFACT_REGISTRY_IMAGE:COMMIT_SHA \
  --region us-central1 \
  --project YOUR_PROJECT_ID
```

The commands above use placeholders for the image path, project ID, and commit SHA. The GitHub Actions workflow provides the configured values automatically.

### Deployment Challenges & Solutions

During Sprint 2, additional configuration was required to establish secure authentication between GitHub Actions and Google Cloud.

Workload Identity Federation and service account permissions were configured to allow automated Docker image uploads and Cloud Run deployments.

The previous deployment trigger was disabled to prevent deployments from bypassing the new automated testing workflow.

During Sprint 3, database migrations were applied to support savings goals and savings contributions.

Sensitive production credentials were also moved to Google Cloud Secret Manager.

### Rollback Process

Google Cloud Run maintains previous application revisions.

If a deployment introduces a problem:

1. Open the Cloud Run service in Google Cloud Console.
2. Navigate to the Revisions section.
3. Select Manage Traffic.
4. Redirect traffic to a previous working revision.
5. Verify that the application works correctly.
6. Resolve the issue before deploying a corrected version.

The rollback process was successfully tested during Sprint 2.

Database migrations must be considered separately because rolling back an application revision does not automatically roll back database changes.

---

## 🔒 Security & Input Validation

Security improvements were implemented during Sprint 3.

### Credential Management

- Local credentials are stored in a `.env` file.
- The `.env` file is excluded from Git version control.
- The Flask secret key is configured through an environment variable.
- Production database credentials are managed through Google Cloud Secret Manager.
- The production Flask secret key is managed through Google Cloud Secret Manager.
- GitHub Actions uses Workload Identity Federation for cloud authentication.

### Database Security

- Parameterized SQL queries are used for database operations.
- Database connections and cursors are closed after use.
- Failed database transactions are rolled back.
- Database constraints help maintain data integrity.

### Input Validation

The application validates:

- Required form fields.
- Positive financial amounts.
- Monetary amounts with a maximum of two decimal places.
- Valid dates.
- Expense categories.
- Month and year selections.
- Existing savings goal identifiers.

Invalid input is rejected before financial records are stored or updated.

### Error Handling

The application displays clear and understandable error messages.

Technical database errors are handled internally instead of displaying sensitive technical information to users.

### Security Considerations

The application is an academic demonstration project and does not currently include individual user accounts or authentication.

The public application should only contain fictional demonstration data.

Previously exposed development or deployment credentials must be rotated before the application is used beyond its demonstration purpose.

---

## 💡 Financial Calculations & Design Decisions

### Monthly Budget

The monthly budget is calculated from the total income registered for the selected month and year.

```text
Monthly Budget = Total Monthly Income
```

This approach avoids requiring users to enter the same income information twice.

### Available Balance

The available balance includes expenses and savings contributions.

```text
Balance = Monthly Budget - Expenses - Monthly Savings
```

### Income vs. Expenses

The income and expense comparison chart displays the difference between income and expenses before savings contributions.

```text
Difference = Total Income - Total Expenses
```

### Savings Progress

Savings progress is calculated using the total contributions associated with a savings goal.

```text
Savings Progress = Total Saved / Target Amount × 100
```

### Example Calculation

| Financial Summary | Amount |
|---|---:|
| Monthly Budget | $3,500.00 |
| Expenses | $1,850.00 |
| Monthly Savings | $500.00 |
| Available Balance | $1,150.00 |
| Income minus Expenses | $1,650.00 |

The application uses Python's `Decimal` type to maintain accuracy when calculating financial amounts.

### Chart Design

The financial charts are implemented using HTML, CSS, and Jinja2.

This approach keeps the application lightweight and avoids introducing additional charting dependencies.

---

## 🔧 Git & GitHub Workflow

The project uses Git and GitHub to track code changes and follow professional development practices.

Development activities include:

- Creating feature branches for new functionality.
- Writing descriptive commit messages.
- Pushing changes to GitHub.
- Creating pull requests.
- Reviewing code changes before merging.
- Running automated tests before integration.
- Merging completed functionality into `main`.
- Automatically deploying successful changes.

### Example Feature Branches

- `feature/postgresql-integration`
- `feature/continuous-deployment`
- `feature/budget-comparison`
- `feature/savings-goals`
- `feature/savings-contributions`
- `feature/spending-categories`
- `feature/income-expense-comparison`
- `feature/financial-summary`
- `feature/security-improvements`
- `feature/ui-ux-improvements`

### Example Commit Messages

- Added the calculation for the difference between income and expenses.
- Added automated tests for monthly spending calculations and chart.
- Completed automated tests for the financial summary.
- Improved monetary input validation and added automated tests.
- Improved the dashboard layout and responsive design.

### Pull Requests

Pull requests were used throughout the project to integrate completed functionality into the main branch.

Changes were reviewed and tested before merging.

The final dashboard design was integrated through Pull Request #23.

### GitHub Repository

https://github.com/annalena-project/expense-budget-tracker

---

## 🚀 Agile Development Process

The project follows an Agile development approach using Jira for planning and task management and Confluence for project documentation.

Development was organized into three sprints.

### 🟢 Sprint 1 – Minimum Viable Product (MVP)

**Target: End of Unit 12**

Completed work:

- Income and expense management.
- Edit and delete functionality.
- PostgreSQL database integration.
- Financial summary calculations.
- Responsive dashboard.
- Docker containerization.
- Initial Google Cloud Run deployment.
- Git feature branches and pull requests.

**Result:** A working and deployed MVP.

### 🟢 Sprint 2 – Production Ready

**Target: End of Unit 13**

Completed work:

- Automated testing using pytest.
- Separate PostgreSQL test database.
- Continuous integration using GitHub Actions.
- Required automated status checks.
- Secure Google Cloud authentication.
- Automated Docker image builds.
- Google Artifact Registry integration.
- Automated Google Cloud Run deployment.
- Deployment safety verification.
- Cloud Run rollback testing.
- Sprint review and retrospective documentation.

**Result:** An automated and tested development and deployment workflow.

### 🟢 Sprint 3 – Final Application

**Target: End of Unit 14**

Completed work:

- Monthly budget planning.
- Monthly budget and expense comparison.
- Savings goals.
- Savings contributions.
- Expense category analytics.
- Monthly spending trends.
- Income and expense comparison.
- Financial summary improvements.
- Security improvements.
- User interface and experience improvements.
- Final testing and deployment verification.

**Result:** A completed financial application with 110 passing automated tests and successful cloud deployment.

---

## 🤖 AI Usage & Development Support

GitHub Copilot and ChatGPT were used throughout the project to support development, testing, troubleshooting, and documentation.

AI-generated suggestions were reviewed before being integrated into the application.

### GitHub Copilot

GitHub Copilot assisted with:

- Flask route implementation.
- Financial calculations.
- PostgreSQL database operations.
- Input validation.
- Automated test creation.
- HTML and CSS improvements.
- GitHub Actions configuration.
- Code review and troubleshooting.

### ChatGPT

ChatGPT assisted with:

- Project planning and technical decisions.
- Jira user stories and acceptance criteria.
- Reviewing generated code.
- Identifying testing requirements.
- Troubleshooting PostgreSQL and Docker.
- Google Cloud deployment configuration.
- Reviewing security improvements.
- Technical documentation.
- Sprint reviews and retrospectives.

### Example 1 – Financial Calculations

GitHub Copilot assisted with implementing financial calculations using Python's `Decimal` type.

The following example illustrates the financial summary logic:

```python
total_income = sum(
    (Decimal(str(entry["amount"])) for entry in income_entries),
    Decimal("0.00"),
)

total_expenses = sum(
    (Decimal(str(entry["amount"])) for entry in expense_entries),
    Decimal("0.00"),
)

balance = total_income - total_expenses - Decimal(str(monthly_savings))
```

During Sprint 3, the calculation was updated to include monthly savings contributions.

The calculations were reviewed and verified through automated tests and sample financial records.

### Example 2 – Automated Testing

GitHub Copilot assisted with creating automated tests for income, expenses, savings goals, and financial analytics.

ChatGPT assisted with reviewing the test cases and identifying missing scenarios.

For example, the financial summary tests were expanded to verify:

- Correct calculations after adding savings contributions.
- Correct zero values when no financial records exist.
- Appropriate error messages when financial data cannot be loaded.

The tests were executed locally and through GitHub Actions.

### Example 3 – Monthly Budget Design

ChatGPT assisted with reviewing the original monthly budget design.

The initial implementation required users to enter a separate monthly budget amount.

After reviewing the workflow, the design was simplified so that the monthly budget is automatically calculated from registered income.

GitHub Copilot assisted with implementing the updated functionality, and automated tests were used to verify the calculations.

This decision reduced duplicate data entry and improved the user experience.

### Example 4 – Security Improvements

GitHub Copilot assisted with reviewing credential management and identifying inconsistent monetary input validation.

ChatGPT assisted with reviewing the security findings and configuring Google Cloud Secret Manager.

The improvements included:

- Moving the Flask secret key to an environment variable.
- Configuring production secrets through Secret Manager.
- Limiting monetary amounts to two decimal places.
- Adding automated validation tests.

The changes were reviewed, tested, and deployed successfully.

### Example 5 – User Interface Improvements

GitHub Copilot assisted with reviewing and improving the dashboard layout.

ChatGPT assisted with reviewing the visual results and organizing the dashboard into a responsive two-column layout.

The improvements included consistent spacing, typography, buttons, charts, and transaction tables.

The final layout was verified through browser testing and automated tests.

### AI Verification Process

AI-generated suggestions were not accepted without review.

The development process included:

1. Reviewing the suggested implementation.
2. Checking that changes matched the acceptance criteria.
3. Running automated tests.
4. Verifying functionality in the browser when applicable.
5. Reviewing Git changes.
6. Committing and pushing approved changes.
7. Verifying GitHub Actions and cloud deployment.

Comments identifying AI-assisted implementation are included in relevant sections of the source code.

---

## 🔍 Troubleshooting

### Application Does Not Start

Verify that the application dependencies are installed:

```bash
python -m pip install -r requirements.txt
```

Check that the `.env` file exists and contains the required environment variables.

Start the application using:

```bash
python -m flask --app app run
```

### PostgreSQL Connection Error

Verify that:

- PostgreSQL is running.
- The database exists.
- The database hostname and port are correct.
- The database username and password are correct.
- The required database tables have been created.

Check the local `.env` configuration.

### Missing Database Tables

Verify that the database schema has been initialized.

For an existing database, review and apply the required database migrations.

Do not delete existing financial records when updating the database schema.

### Flask Secret Key Error

Verify that `FLASK_SECRET_KEY` is configured in the local `.env` file.

For the production application, verify the Secret Manager configuration in Google Cloud Run.

### Automated Tests Fail

Verify that the development dependencies are installed:

```bash
python -m pip install -r requirements-dev.txt
```

Check that the test database container is running:

```bash
docker ps
```

If necessary, start the existing test database container:

```bash
docker start expense-tracker-test-db
```

Verify that the test database schema has been initialized.

Run the tests again:

```bash
python -m pytest -v
```

### Docker Container Does Not Start

Verify that Docker Desktop is running.

Check that the Docker image was built successfully.

Review container logs:

```bash
docker logs expense-tracker-final
```

Verify the environment variables and database connection configuration.

### Docker Displays an Older Application Version

Verify that the local main branch contains the latest changes:

```bash
git switch main
git pull origin main
```

Stop the previous container:

```bash
docker stop expense-tracker-final
```

Rebuild the Docker image:

```bash
docker build -t expense-budget-tracker .
```

Start a new container using the updated image.

### Local Application Is Not Accessible

Verify that the application is running and that the correct port is being used.

| Environment | URL |
|---|---|
| Local Flask application | http://127.0.0.1:5000 |
| Docker application | http://localhost:8080 |

### GitHub Actions Deployment Fails

Open the Actions section of the GitHub repository and review the failed workflow.

Verify that:

- Automated tests pass.
- GitHub repository variables are configured correctly.
- Workload Identity Federation is configured correctly.
- The deployment service account has the required permissions.
- Artifact Registry and Cloud Run are available.

Resolve the issue before attempting another deployment.

### Cloud Application Is Not Accessible

Verify the Cloud Run service status and revision logs.

Check that:

- The latest revision was deployed successfully.
- The container is listening on the correct port.
- The Cloud SQL connection is configured.
- Required environment variables are available.
- Secret Manager permissions are configured correctly.
- Traffic is directed to a working revision.

If necessary, use the documented rollback process.

---

## ✅ Final Testing & Verification

Final verification was completed during Sprint 3.

| Verification | Status |
|---|---|
| Income and expense functionality | ✅ Passed |
| Monthly budget functionality | ✅ Passed |
| Savings goals and contributions | ✅ Passed |
| Financial calculations | ✅ Passed |
| Expense category analytics | ✅ Passed |
| Monthly spending trends | ✅ Passed |
| Income and expense comparison | ✅ Passed |
| Input validation | ✅ Passed |
| Automated test suite | ✅ 110 Passed |
| Responsive dashboard | ✅ Verified |
| Docker build | ✅ Passed |
| Docker runtime | ✅ Verified |
| GitHub Actions | ✅ Passed |
| Google Cloud Run deployment | ✅ Passed |
| Public application URL | ✅ Verified |
| Production database connection | ✅ Verified |

No remaining functional bugs were identified during the final verification.

The final application was successfully deployed and verified through its public Google Cloud Run URL.

---

## 📸 Application Screenshots

### Sprint 1 MVP Dashboard

![Expense & Budget Tracker MVP Dashboard](screenshots/dashboard.png)

The initial dashboard provided income and expense management and basic financial calculations.

### Sprint 3 – Final Dashboard

![Expense & Budget Tracker Final Dashboard](screenshots/final-dashboard.png)

The final application includes monthly budget planning, savings goals, financial analytics, and an improved responsive dashboard.

The complete dashboard can be viewed through the live application:

https://expense-budget-tracker-git-666317662633.us-central1.run.app

---

## 📚 Project Documentation

Project planning and development documentation is maintained using:

- **Jira:** Epics, user stories, subtasks, acceptance criteria, time tracking, and sprint progress.
- **Confluence:** Project overview, technical decisions, development challenges, sprint reviews, and retrospectives.
- **GitHub:** Source code, commit history, pull requests, automated testing, deployment workflows, and technical documentation.

### Jira Project

https://annasch.atlassian.net/jira/software/projects/SCRUM/boards/1/backlog?epics=visible

### Confluence Space

https://annasch.atlassian.net/wiki/x/AYAG

### GitHub Repository

https://github.com/annalena-project/expense-budget-tracker

### Live Application

https://expense-budget-tracker-git-666317662633.us-central1.run.app

---

## 📌 Current Project Status

✅ **Sprint 1 – MVP Development Completed**

✅ **Sprint 2 – Automated Testing and CI/CD Completed**

✅ **Sprint 3 – Final Application Development Completed**

The Expense & Budget Tracker provides a working financial dashboard with income and expense management, monthly budget planning, savings goals, savings contributions, and financial analytics.

The application includes automated testing, input validation, secure credential management, Docker containerization, and automated cloud deployment.

All 110 automated tests passed successfully.

The final application is deployed on Google Cloud Run and connected to PostgreSQL through Google Cloud SQL.

---

## 🎓 Academic Project

This application was developed as a final project for the **Modern Technologies** course at **North Park University, Chicago**.

**Project:** Expense & Budget Tracker  
**Project Type:** Personal Finance & Analytics Web Application  
**Developer:** Anna-Lena Schaeffer  
**Year:** 2026

---
