# Nimbus Campus: Well-Architected Self-Assessment

Scope: the deployed system in resource group `nimbus_campus_rg` (App Service B1 Linux, Azure SQL serverless, Blob Storage, Application Insights with a Log Analytics workspace, GitHub Actions). Five pillars are assessed. Each has the current state, the main gap, and the trade-off we accepted.

## Cost Optimization

Current state
- Azure SQL uses the serverless tier (`GP_S_Gen5_1`, minimum 0.5 vCore, auto-pause after 60 minutes), so compute is not billed while the database is paused.
- One resource group, so everything can be deleted together after the defense.
- A US$80 monthly budget with email alerts at 50%, 75% and 90%.
- Blob Storage is Standard LRS, the cheapest redundancy option.

Gap
- Serverless compute is the largest variable cost. At list price (East Asia) it is about US$0.78 per vCore-hour, so an awake database at the 0.5 vCore minimum costs about US$0.39 per hour. Every app restart runs `db upgrade`, which wakes the database. See `COST_SUMMARY.md`.

Trade-off
- We chose B1 instead of the free F1 tier. F1 has a daily CPU quota and no Always On, which risks a cold or throttled site during the live demo. B1 costs about US$14.60 per month if left running, and we accept that for demo reliability.

## Security

Current state
- Passwords are hashed, CSRF protection is on for form posts, and role checks run on the server.
- The Blob container is private (`allowBlobPublicAccess: false`). Images are served with a one-hour read-only SAS token generated at page render time, so links never expire in the database and are never permanent.
- The web app is HTTPS only, the database connection uses TLS (`Encrypt=yes`), and the CI/CD secrets live in GitHub encrypted secrets.
- `SECRET_KEY` is a random value per deployment, not derived from resource names.

Gaps
- The SQL firewall rule `AllowAzureServices` (0.0.0.0) lets any Azure-hosted service reach the SQL endpoint, so the SQL login and password are the real protection.
- The application connects with the SQL admin login, not a least-privilege database user.
- Secrets sit in App Service settings instead of Key Vault, and the publish profile uses basic authentication.

Trade-off
- Private endpoints, managed identity and Key Vault would close these gaps but add cost and setup time that the student budget and timeline do not justify. The accepted risk is documented here and mitigated by a strong SQL password.

## Reliability

Current state
- `/health` gives App Service and the demo a liveness check.
- Alembic migrations make schema changes repeatable, and the startup script applies them before the app serves traffic.
- Booking overlap checks and database constraints protect data integrity.
- Azure SQL automated backups with point-in-time restore are a platform default, and we did not change the retention.

Gaps
- A single B1 instance and no staging slot, so a bad deployment briefly affects users and a failed instance means downtime.
- Resources are in East Asia only, with no failover region.

Trade-off
- Serverless auto-pause means the first request after idle time can be slow while the database resumes. We accept that latency in exchange for not paying for idle compute.

## Operational Excellence

Current state
- GitHub Actions runs the test suite on every push to `main` and deploys only if the tests pass.
- Infrastructure is defined in `infrastructure/main.bicep`, so the environment can be rebuilt from the repository.
- Application Insights (via the Azure Monitor OpenTelemetry distro) collects requests, failures, SQL dependencies, exceptions, logs and Live Metrics for the telemetry walkthrough.

Gaps
- No alert rules on failures or response time, and no deployment slot for safe rollbacks.
- The Bicep file is deployed by hand from Cloud Shell, not by the pipeline.

Trade-off
- We kept infrastructure deployment manual to avoid giving the pipeline subscription-level permissions. Application deployment is fully automated.

## Performance Efficiency

Current state
- Two Gunicorn workers with a request timeout, indexed booking queries, and images served from Blob Storage instead of the database.
- Serverless SQL scales between 0.5 and 1 vCore with load.

Gaps
- No load test has been run, so capacity under many simultaneous users is unmeasured.
- Booking conflict checks rely on database constraints and queries, not on process memory, which is the correct choice with two workers, but it has not been stress tested.

Trade-off
- A 1 vCore serverless cap and a B1 plan keep cost low and are enough for a class-sized user base, but they would need to scale up for a real campus rollout.

## Review notes

Prices and limits change. Re-check SKUs and cost in the Azure portal before relying on any figure here.
