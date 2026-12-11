# Nimbus Campus Cost Summary

## Allocations

- Azure for Students credit: US$100
- Project budget: US$80 per month, alerts at 50% (US$40), 75% (US$60) and 90% (US$72)
- Scope: the budget is set at billing-account scope, alert emails go to the account owner
- All resources are in one resource group: `nimbus_campus_rg`

## Deployed resources and list prices (East Asia, retail price API, 2026-12-11)

| Resource | Deployed SKU | List price | Monthly estimate |
|---|---|---|---|
| App Service plan | B1 Linux | US$0.02 per hour | about US$14.60 if left running 24/7 |
| Azure SQL Database | Serverless `GP_S_Gen5_1`, 0.5 to 1 vCore, auto-pause 60 min | US$0.777 per vCore-hour compute, US$0.1725 per GB-month storage | depends on awake hours, see below |
| Storage account | Standard LRS, hot tier | about US$0.022 to 0.024 per GB-month | under US$0.10 for a few hundred MB |
| Application Insights and Log Analytics | Workspace-based | pay per GB ingested | not priced here, verify in the portal |

## What drives the bill

The database is the cost driver. While awake at the 0.5 vCore minimum it costs about US$0.39 per hour. It is billed only while awake, and it pauses after 60 minutes without connections. The app wakes it on every restart, because the startup script runs database migrations.

| Database awake per day | Database per 30 days | Plus B1 24/7 | Against the US$80 budget |
|---|---|---|---|
| 2 hours | about US$23 | about US$38 | inside |
| 4 hours | about US$47 | about US$62 | inside |
| 8 hours | about US$93 | about US$108 | over |

These figures are estimates from list prices, not invoices. Compute above 0.5 vCore under load costs more.

## Actual spend

No cost rows were returned by the Azure consumption API on 2026-12-11, a few hours after deployment. Cost data can lag by up to a day. Before submission, open Cost Management for `nimbus_campus_rg`, and paste the real figures and a screenshot into this section.

## Cost rules

1. Keep all resources in the single project resource group.
2. Avoid unnecessary restarts and idle sessions, because each one can wake the database for at least an hour.
3. Stop the web app between demos and delete the resource group after the defense.
4. Check Cost Management weekly and react to the 50% alert.
