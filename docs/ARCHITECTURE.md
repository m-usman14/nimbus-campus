# Nimbus Campus Azure Architecture

## Proposed architecture

```mermaid
flowchart LR
    User[Student or Teacher] --> DNS[Azure App Service URL]
    Admin[Administrator] --> DNS
    DNS --> App[Azure App Service\nLinux Python 3.12\nFlask + Gunicorn]
    App --> SQL[(Azure SQL Database\nServerless or General Purpose)]
    App --> Blob[(Azure Blob Storage\nResource Images)]
    App --> Insights[Azure Application Insights]
    GitHub[GitHub Repository] --> Actions[GitHub Actions]
    Actions -->|Publish app| App
    User --> Browser[Browser]
```

## Components

- **PaaS:** Azure App Service hosts the Flask application and Gunicorn process.
- **Managed database:** Azure SQL Database stores relational application data.
- **Object storage:** Azure Blob Storage stores resource images.
- **Observability:** Application Insights receives request and application telemetry.
- **Automation:** GitHub Actions tests and deploys from `main`.

## Data flow

1. The browser sends HTTP requests through the App Service endpoint.
2. Flask performs authentication, role checks, validation, and SQLAlchemy operations.
3. SQLAlchemy executes Azure SQL statements using the `DATABASE_URL` setting.
4. Resource images are uploaded through the Azure Storage SDK.
5. Application Insights receives logs and request telemetry.

## Notes

The visual deliverable is `docs/architecture.svg`, drawn with Azure icons. The Mermaid diagram above is a text version of the same design. Telemetry uses the Azure Monitor OpenTelemetry distro, which sends requests, SQL dependencies, exceptions, logs and Live Metrics to Application Insights.
