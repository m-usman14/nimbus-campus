# Final Demonstration Guide

## Before the defense

1. Start the local app:

```powershell
Set-Location C:\Users\muham\Desktop\nimbs\NimbusCampus
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe run.py
```

2. Confirm the home and health pages.
3. Create a student and teacher account.
4. Initialize the administrator with `python -m flask --app run.py init-admin`.
5. Seed resources with `python -m flask --app run.py seed-resources`.
6. Run `python -m pytest -q`.

## Demonstration sequence

1. Show registration and login for a student.
2. Search and filter resources.
3. Submit a valid booking request.
4. Submit an overlapping request and show the conflict message.
5. Cancel a booking from booking history.
6. Sign in as an administrator.
7. Approve one booking and reject another.
8. Create, edit, archive, restore, and delete a resource.
9. Disable a test student account and show protected-session behavior.
10. Show Application Insights, App Service logs, Azure SQL, and Blob Storage when deployed.

## Backup points

Keep the local SQLite database and test suite as a fallback if Azure cold start or network access affects the live demo.
