# Azure Well-Architected Assessment

## Cost Optimization

- Use Azure App Service F1 for a local demonstration if available and suitable.
- Use Azure SQL Database serverless with auto-pause for a low-cost student project.
- Use a single-resource Blob Storage account and lifecycle rules for unused resources.
- Apply an $80 project budget to the resource group and alerts at 50%, 75%, and 90%.
- Delete unused App Service slots, databases, storage accounts, and test resources after defense.

Trade-off: serverless and free tiers may add cold-start latency or impose feature limits.

## Security

- Store secrets as App Service environment variables or GitHub encrypted secrets.
- Never commit database strings, storage keys, publish profiles, or Application Insights keys.
- Hash passwords with Werkzeug password hashing.
- Restrict public registration to student and teacher roles.
- Protect POST operations with CSRF tokens.
- Restrict actions with Flask-Login and server-side role checks.
- Prefer Azure managed identity and least-privilege access where supported.

Trade-off: managed identity and private networking add setup complexity for a small student application.

## Reliability

- Health endpoint supports App Service monitoring.
- Migrations provide repeatable database upgrades.
- Pending/approved booking overlap checks prevent conflicting reservations.
- Database constraints reject invalid booking intervals.
- Application Insights records request and application errors.
- Backup and restore settings must be selected according to the Azure SQL tier.

Trade-off: serverless auto-pause may delay the first database request.

## Operational Excellence

- GitHub Actions runs tests before deployment.
- Health and request logging support basic diagnostics.
- Alembic migrations provide repeatable database changes.
- App Service and Azure logs provide deployment and runtime evidence.
- After deployment, the team should verify `/health`, migration logs, login, bookings, resource uploads, and dashboard behavior.

Trade-off: the repository does not yet contain live alert rules or an on-call/runbook automation system.

## Performance Efficiency

- SQLAlchemy query indices cover booking resource/date/status operations.
- Blob storage separates image objects from relational data.
- Gunicorn runs with bounded worker count and timeout.
- SQL serverless should scale capacity based on workload while minimizing idle cost.

Trade-off: two workers and process-local in-memory locks do not replace Azure SQL concurrency controls; live load testing is required.

## Operational cost caveats

Current Azure pricing, region availability, and student credit terms can change. Verify all SKUs and final cost estimates in the Azure Portal immediately before provisioning.
