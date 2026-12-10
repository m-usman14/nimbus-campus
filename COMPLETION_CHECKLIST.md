# Nimbus Campus Completion Checklist

Status values:

- [x] Complete locally and source-validated
- [ ] Requires Azure authorization/account
- [ ] Requires GitHub authorization/account
- [ ] Requires real browser/device testing

## Local application

- [x] Flask application factory
- [x] Environment configuration
- [x] SQLite development database
- [x] Migrations
- [x] User, Resource, and Booking models
- [x] Password hashing
- [x] Student/teacher/admin roles
- [x] Login, logout, registration
- [x] CSRF protection
- [x] Role-protected dashboards
- [x] Resource search/filter
- [x] Resource create/edit/archive/restore/delete
- [x] User enable/disable/role management
- [x] Booking create/cancel/history
- [x] Pending/approved conflict prevention
- [x] Admin approve/reject
- [x] Custom error pages
- [x] Health endpoint
- [x] Responsive CSS and mobile menu source
- [x] 18 automated pytest cases

## Local deployment artifacts

- [x] `requirements.txt`
- [x] `Procfile`
- [x] `startup.sh`
- [x] Azure SQL configuration
- [x] Blob Storage local/Azure service abstraction
- [x] Application Insights hook
- [x] GitHub Actions YAML
- [x] Infrastructure Bicep template and parameter example
- [x] Azure deployment PowerShell script
- [x] Architecture SVG and Mermaid source
- [x] Testing documentation
- [x] WAF assessment
- [x] Cost planning summary
- [x] Demonstration guide
- [x] Azure Portal runbook
- [x] GitHub setup runbook
- [x] Browser/device checklist

## Azure account required

- [ ] Resource group created
- [ ] App Service created and configured
- [ ] Azure SQL Server/Database created
- [ ] SQL serverless auto-pause configured
- [ ] SQL firewall or private access verified
- [ ] Microsoft ODBC runtime verified
- [ ] Azure SQL migration applied
- [ ] Blob container created
- [ ] Private Blob image upload and SAS read verified
- [ ] Application Insights resource created
- [ ] Live request and error telemetry verified
- [ ] $80 budget and 50/75/90% alerts created
- [ ] Actual SKU and cost screenshot recorded
- [ ] Deployed HTTPS URL verified
- [ ] First admin initialized

## GitHub account required

- [ ] GitHub repository remote configured
- [ ] Main branch pushed
- [ ] `AZURE_WEBAPP_NAME` secret configured
- [ ] `AZURE_WEBAPP_PUBLISH_PROFILE` secret configured
- [ ] GitHub Actions test job succeeds
- [ ] GitHub Actions deployment job succeeds
- [ ] Deployed revision matches the repository

## Real browser/device testing required

- [ ] Desktop Chrome verification
- [ ] Desktop Edge verification
- [ ] Desktop Firefox verification
- [ ] Mobile 360x800 verification
- [ ] Mobile 390x844 verification
- [ ] Tablet 768x1024 verification
- [ ] Laptop 1280x720 verification
- [ ] Desktop 1440x900 verification
- [ ] Desktop 1920x1080 verification
- [ ] Live overlap prevention verified
- [ ] Live admin approval/rejection verified
- [ ] Live Blob image rendering verified
- [ ] Console and network errors checked

## External evidence

- [ ] Azure resource screenshot
- [ ] Budget and alert screenshot
- [ ] Azure SQL screenshot
- [ ] Blob Storage screenshot
- [ ] Application Insights screenshot
- [ ] App Service deployment screenshot
- [ ] GitHub Actions success screenshot
- [ ] Browser/device screenshots
