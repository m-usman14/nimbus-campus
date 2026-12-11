targetScope = 'resourceGroup'

@description('Azure region')
param location string = resourceGroup().location

@description('Globally unique storage account name')
param storageAccountName string

@description('Globally unique App Service name')
param appName string

@description('Globally unique SQL logical server name')
param sqlServerName string

@description('Azure SQL administrator login')
param sqlAdminLogin string

@secure()
@description('Azure SQL administrator password')
param sqlAdminPassword string

@description('Azure SQL database name')
param databaseName string = 'nimbuscampus'

@allowed([
  'B1'
  'F1'
])
param appServiceSku string = 'B1'

@description('Flask SECRET_KEY. A new random value is generated per deployment unless supplied.')
@secure()
param flaskSecretKey string = newGuid()

var appServicePlanName = '${appName}-plan'
var appServiceTier = appServiceSku == 'F1' ? 'Free' : 'Basic'
var workspaceName = '${appName}-logs'
var insightsName = '${appName}-insights'

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageAccountName
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    allowBlobPublicAccess: false
  }
}

resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' = {
  parent: storage
  name: 'default'
}

resource container 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  parent: blobService
  name: 'nimbus-resources'
  properties: {
    publicAccess: 'None'
  }
}

resource logWorkspace 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: workspaceName
  location: location
  properties: {
    retentionInDays: 30
  }
}

resource insights 'Microsoft.Insights/components@2020-02-02' = {
  name: insightsName
  location: location
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logWorkspace.id
  }
}

resource sqlServer 'Microsoft.Sql/servers@2023-08-01-preview' = {
  name: sqlServerName
  location: location
  properties: {
    administratorLogin: sqlAdminLogin
    administratorLoginPassword: sqlAdminPassword
    publicNetworkAccess: 'Enabled'
  }
}

resource sqlDatabase 'Microsoft.Sql/servers/databases@2023-08-01-preview' = {
  parent: sqlServer
  name: databaseName
  location: location
  sku: {
    name: 'GP_S_Gen5'
    tier: 'GeneralPurpose'
    family: 'Gen5'
    capacity: 1
  }
  properties: {
    autoPauseDelay: 60
    minCapacity: json('0.5')
  }
}

resource sqlFirewallAzure 'Microsoft.Sql/servers/firewallRules@2023-08-01-preview' = {
  parent: sqlServer
  name: 'AllowAzureServices'
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '0.0.0.0'
  }
}

resource plan 'Microsoft.Web/serverfarms@2023-12-01' = {
  name: appServicePlanName
  location: location
  sku: {
    name: appServiceSku
    tier: appServiceTier
  }
  kind: 'linux'
  properties: {
    reserved: true
  }
}

resource app 'Microsoft.Web/sites@2023-12-01' = {
  name: appName
  location: location
  kind: 'app,linux'
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'PYTHON|3.12'
      appCommandLine: 'bash startup.sh'
      alwaysOn: appServiceSku == 'F1' ? false : true
    }
  }
}

resource appSettings 'Microsoft.Web/sites/config@2023-12-01' = {
  parent: app
  name: 'appsettings'
  properties: {
    APP_ENV: 'production'
    SCM_DO_BUILD_DURING_DEPLOYMENT: 'true'
    SECRET_KEY: flaskSecretKey
    DATABASE_URL: 'mssql+pyodbc://${sqlAdminLogin}:${sqlAdminPassword}@${sqlServerName}${environment().suffixes.sqlServerHostname}:1433/${databaseName}?driver=ODBC+Driver+18+for+SQL+Server&Encrypt=yes&TrustServerCertificate=no&Connection+Timeout=30'
    AZURE_STORAGE_CONNECTION_STRING: 'DefaultEndpointsProtocol=https;AccountName=${storage.name};AccountKey=${storage.listKeys().keys[0].value};EndpointSuffix=${environment().suffixes.storage}'
    AZURE_STORAGE_CONTAINER: 'nimbus-resources'
    APPLICATIONINSIGHTS_CONNECTION_STRING: insights.properties.ConnectionString
  }
}

output appUrl string = 'https://${app.properties.defaultHostName}'
output sqlServerFqdn string = '${sqlServerName}${environment().suffixes.sqlServerHostname}'
output storageAccountName string = storage.name
