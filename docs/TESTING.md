# Nimbus Campus Testing Guide

## Local test suite

Run:

```powershell
& C:\Users\muham\Desktop\nimbs\.venv312\Scripts\python.exe -m pytest -q
```

The suite uses an in-memory SQLite database and disables CSRF for isolated Flask test-client requests.

## Current coverage

The suite covers:

- Public home and health routes
- Login-required routes
- Student and teacher registration
- Rejection of public admin registration
- Login and logout
- Role authorization
- Disabled-user sessions
- Invalid booking times and past dates
- Pending and approved conflict prevention
- Adjacent time-slot acceptance
- Cancelled and rejected booking exclusions
- Admin approval and rejection
- Archived-resource approval protection
- Resource creation and restoration
- User account disabling

## Manual browser checks

1. Register a student and sign in.
2. Open `/resources` and filter by name or category.
3. Submit a booking using a future date.
4. Create an overlapping booking and confirm it is rejected.
5. Open `/bookings` and cancel an eligible request.
6. Initialize an administrator with `init-admin`.
7. Sign in as the administrator and open `/admin/dashboard`.
8. Approve or reject a pending request.
9. Open `/admin/resources` to create, edit, archive, restore, or delete resources.
10. Open `/admin/users` to disable a test account or change a role.

## CI

GitHub Actions runs `pytest -q` before deployment. The test job must pass before the workflow deploys.
