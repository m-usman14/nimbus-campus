using './main.bicep'

param location = 'REPLACE_WITH_AZURE_REGION'
param storageAccountName = 'REPLACE_WITH_GLOBAL_UNIQUE_STORAGE_NAME'
param appName = 'REPLACE_WITH_GLOBAL_UNIQUE_APP_NAME'
param sqlServerName = 'REPLACE_WITH_GLOBAL_UNIQUE_SQL_SERVER_NAME'
param sqlAdminLogin = 'REPLACE_WITH_SQL_ADMIN_LOGIN'
param sqlAdminPassword = readEnvironmentVariable('SQL_ADMIN_PASSWORD')
param databaseName = 'nimbuscampus'
param appServiceSku = 'B1'
