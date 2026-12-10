<<<<<<< HEAD
# Nimbus Campus

A university resource booking platform built with Flask, SQLAlchemy, Flask-Login, Azure SQL, Azure Blob Storage, and GitHub Actions.

## Features

- Student, teacher, and administrator roles
- Registration, login, logout, password hashing, and CSRF protection
- Resource search and category filtering
- Booking creation, history, cancellation, approval, and rejection
- Pending and approved overlap prevention
- Admin resource and user management
- SQLite local database and Azure SQL configuration
- Azure Blob resource-image storage
- Application Insights telemetry hooks

## Documentation

- [Testing guide](docs/TESTING.md)
- [Azure architecture](docs/ARCHITECTURE.md)
- [Well-Architected assessment](docs/WELL_ARCHITECTED.md)
- [Cost summary](docs/COST_SUMMARY.md)
- [Final demonstration guide](docs/DEMO_GUIDE.md)
- [Project status](docs/PROJECT_STATUS.md)
- [Azure Portal provisioning guide](docs/AZURE_PORTAL_GUIDE.md)
- [GitHub setup and CI/CD guide](docs/GITHUB_SETUP_GUIDE.md)
- [Browser and device testing checklist](docs/BROWSER_TESTING.md)
- [Master completion checklist](COMPLETION_CHECKLIST.md)
- [Architecture SVG](docs/architecture.svg)
- [Azure infrastructure template](infrastructure/main.bicep)

## Azure configuration

Set these App Service application settings without storing real values in source control:

- `APP_ENV=production`
- `SECRET_KEY=<random secret>`
- `DATABASE_URL=<Azure SQL SQLAlchemy URL>`
- `AZURE_STORAGE_CONNECTION_STRING=<Azure Blob Storage connection string>`
- `AZURE_STORAGE_CONTAINER=nimbus-resources`

Azure SQL SQLAlchemy format:

```text
mssql+pyodbc://USERNAME:PASSWORD@SERVER.database.windows.net:1433/DATABASE?driver=ODBC+Driver+18+for+SQL+Server&Encrypt=yes&TrustServerCertificate=no&Connection+Timeout=30
```

The app uses SQLite automatically when `DATABASE_URL` is not set. Resource images use Azure Blob Storage when `AZURE_STORAGE_CONNECTION_STRING` is set; otherwise they are stored locally for development.

## Azure App Service deployment

Use a Linux App Service plan with Python 3.12. Set the startup command to:

```text
bash startup.sh
```

Configure these App Service settings:

- `APP_ENV=production`
- `SECRET_KEY=<generated secret>`
- `DATABASE_URL=<Azure SQL SQLAlchemy URL>`
- `AZURE_STORAGE_CONNECTION_STRING=<Blob Storage connection string>`
- `APPLICATIONINSIGHTS_CONNECTION_STRING=<Application Insights connection string>`

Configure these GitHub repository secrets before deployment:

- `AZURE_WEBAPP_NAME`: Azure App Service name.
- `AZURE_WEBAPP_PUBLISH_PROFILE`: App Service publish profile XML.

Pushes to `main` run tests and deploy through `.github/workflows/deploy.yml`. Azure App Service, SQL, Blob Storage, Application Insights, and publish-profile credentials must be created manually in Azure.

## Day 1: Local setup

Requirements:

- Python 3.12
- Windows PowerShell
- The project virtual environment in `C:\Users\muham\Desktop\nimbs\.venv312`

Start the application:

```powershell
Set-Location C:\Users\muham\Desktop\nimbs\NimbusCampus
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe run.py
```

Open:

- Application: http://127.0.0.1:5000
- Health check: http://127.0.0.1:5000/health

Run tests:

```powershell
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe -m pytest -q
```

Initialize database migrations:

```powershell
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe -m flask --app run.py db init
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe -m flask --app run.py db migrate -m "Initial Nimbus Campus schema"
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe -m flask --app run.py db upgrade
```

Add sample resources for local development:

```powershell
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe -m flask --app run.py seed-resources
```

Create the first administrator (this command will not be available through public registration):

```powershell
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe -m flask --app run.py init-admin
```

The local database is SQLite and is stored under the Flask instance directory. Public registration creates only student or teacher accounts. Azure SQL and production settings are configured through environment variables.

## Project structure

- `app/__init__.py`: application factory
- `app/extensions.py`: SQLAlchemy and Flask-Login setup
- `app/routes/`: Flask blueprints
- `app/models/`: database models
- `app/templates/`: Jinja HTML templates
- `app/static/`: CSS and browser assets
- `tests/`: automated tests
- `docs/`: testing, architecture, governance, cost, and demonstration documents
- `config.py`: environment configuration
=======
# nimbus-campus
Cloud-Based University Resource Booking and Management System
>>>>>>> f7a4b6d729c7c20984d8cbce662f22f28006dff0
