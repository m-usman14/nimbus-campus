# GitHub and CI/CD Setup Guide

## 1. Create or select the repository

1. Sign in to GitHub.
2. Create a private repository for Nimbus Campus if one is not already created.
3. In VS Code, run `git remote -v` to see if a remote exists.
4. Add the remote only after confirming the repository URL.

Example remote command:

```powershell
Set-Location C:\Users\muham\Desktop\nimbs\NimbusCampus
git remote add origin https://github.com/ACCOUNT/NimbusCampus.git
git branch -M main
git push -u origin main
```

Do not place account names or secrets in source files.

## 2. Create GitHub secrets

Open the GitHub repository:

1. Select **Settings**.
2. Select **Secrets and variables**.
3. Select **Actions**.
4. Select **New repository secret**.
5. Add `AZURE_WEBAPP_NAME` with the exact App Service app name.
6. Download or use the App Service publish profile.
7. Add `AZURE_WEBAPP_PUBLISH_PROFILE` with the complete publish-profile XML.

Treat the publish profile as a credential. Never commit or paste it into a README.

## 3. Run the workflow

1. Open **Actions**.
2. Select **Deploy Nimbus Campus**.
3. Confirm the workflow is on `main`.
4. Push a commit or use **Run workflow** if manually enabled.
5. Open the test job and confirm `python -m pytest -q` passed.
6. Open the deploy job and confirm Azure App Service deployment succeeded.
7. Record the deployment URL only after it is returned by Azure.

## 4. CI/CD failure response

If tests fail:

- Fix the source issue locally.
- Run `python -m pytest -q` locally.
- Commit and push again.

If deployment fails:

- Verify the App Service name secret.
- Replace or refresh the publish profile.
- Verify the App Service startup command.
- Inspect the GitHub deploy output and App Service logs.

No successful deployment should be reported until GitHub and Azure return it.
