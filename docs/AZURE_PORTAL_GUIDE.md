# Azure Portal Provisioning Guide

This guide contains no credentials or resource results. Fill values from the resources you create.

## 1. Create the resource group

1. Sign in at portal.azure.com.
2. Open **Resource groups**.
3. Select **Create**.
4. Enter an appropriate name under `nimbus-campus-rg`.
5. Select the lowest-cost region available to your subscription.
6. Review and create.

## 2. Create App Service

1. Open **App Services** and select **Create**.
2. Choose the resource group.
3. Enter a globally unique app name.
4. Publish: Code.
5. Runtime stack: Python 3.12 on Linux.
6. Use F1 if available; otherwise select the lowest suitable B1 plan and confirm region/availability.
7. Review and create.

## 3. Create Azure SQL

1. Open **Create a resource** and select **Azure SQL**.
2. Select SQL Database and the dedicated resource group.
3. Create or select a logical SQL server.
4. Set a unique server name, administrator login, and password.
5. Store the password only in App Service settings or a password manager.
6. Select SQL serverless/General Purpose serverless if available.
7. Set auto-pause and the smallest suitable vCore/minimum settings.
8. Open the server's **Networking** page and add the required App Service outbound access rule or configure private networking.

## 4. Create Blob Storage

1. Open **Storage accounts** and select **Create**.
2. Use Standard, locally redundant storage if suitable.
3. Use the dedicated resource group and a globally unique account name.
4. Open **Containers**, create `nimbus-resources`, and keep public access disabled.
5. Open **Access keys** and copy the connection string only into App Service configuration.

## 5. Create Application Insights

1. Open **Application Insights** and select **Create**.
2. Use the dedicated resource group and region.
3. Link or create a Log Analytics workspace.
4. Copy the connection string from **Overview** or **Properties**.

## 6. Configure App Service settings

Open App Service > **Settings** > **Environment variables** and add:

- `APP_ENV=production`
- `SECRET_KEY=<random secret generated locally>`
- `DATABASE_URL=<Azure SQL SQLAlchemy URL>`
- `AZURE_STORAGE_CONNECTION_STRING=<storage connection string>`
- `AZURE_STORAGE_CONTAINER=nimbus-resources`
- `APPLICATIONINSIGHTS_CONNECTION_STRING=<Application Insights connection string>`

Set the startup command to:

```text
bash startup.sh
```

## 7. Configure SQL firewall

Open SQL server > **Networking**. If App Service service endpoints are not sufficient, add the required inbound rule. Do not enable public access as an unknown-wide rule if private networking or managed identity is available.

## 8. Validate deployment

1. Open App Service **Log stream**.
2. Verify migration startup and Gunicorn startup.
3. Open `/health` on the App Service URL.
4. Open `/` and `/login`.
5. Initialize the first administrator using App Service SSH or Kudu only if local CLI migration is not possible.
6. Create and verify a test resource image.
7. Confirm Azure SQL tables and Application Insights request data.

## 9. Configure costs and alerts

1. Open **Cost Management + Billing**.
2. Open **Budgets** and create an $80 budget for the resource group.
3. Add alerts at 50%, 75%, and 90%.
4. Confirm actual Portal prices and activate auto-pause settings.

Do not stop at a successful deployment; verify SQL migration, Blob image access, HTTPS, health, logs, and cleanup instructions.
