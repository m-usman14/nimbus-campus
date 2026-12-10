param(
    [Parameter(Mandatory = $true)]
    [string]$SubscriptionId,

    [Parameter(Mandatory = $true)]
    [string]$ResourceGroup,

    [Parameter(Mandatory = $true)]
    [string]$Location,

    [Parameter(Mandatory = $true)]
    [string]$AppName,

    [Parameter(Mandatory = $true)]
    [string]$StorageAccountName,

    [Parameter(Mandatory = $true)]
    [string]$SqlServerName,

    [Parameter(Mandatory = $true)]
    [string]$SqlAdminLogin,

    [Parameter(Mandatory = $true)]
    [SecureString]$SqlAdminPassword
)

az account set --subscription $SubscriptionId
if ($LASTEXITCODE -ne 0) { throw 'Unable to select the Azure subscription.' }

az group create --name $ResourceGroup --location $Location
if ($LASTEXITCODE -ne 0) { throw 'Unable to create the resource group.' }

$password = [Runtime.InteropServices.Marshal]::PtrToStringBSTR(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($SqlAdminPassword)
)

az deployment group create `
    --name nimbus-campus `
    --resource-group $ResourceGroup `
    --template-file "$PSScriptRoot\main.bicep" `
    --parameters `
        location=$Location `
        appName=$AppName `
        storageAccountName=$StorageAccountName `
        sqlServerName=$SqlServerName `
        sqlAdminLogin=$SqlAdminLogin `
        sqlAdminPassword=$password `
        databaseName=nimbuscampus `
        appServiceSku=B1

if ($LASTEXITCODE -ne 0) { throw 'Bicep deployment failed.' }

az deployment group show `
    --resource-group $ResourceGroup `
    --name nimbus-campus `
    --query properties.outputs `
    --output table
