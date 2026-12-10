# Nimbus Campus Cost Summary

## Allocations

- Total Azure Student credit: $100
- Nimbus Campus project budget: $80
- Reserved resource group: one dedicated group
- Spending alert thresholds: 50%, 75%, and 90%

## Planned resources

| Resource | Recommended starting tier | Cost-control decision |
|---|---|---|
| App Service | F1 if available; otherwise low-cost B1 | Stop or delete after demonstration |
| Azure SQL | Serverless with auto-pause | Small max vCore, short pause, limited storage |
| Blob Storage | Standard LRS | Single container, delete test uploads |
| Application Insights | Workspace-connected basic usage | Disable or reduce test telemetry, set retention |

## Cost rules

1. Create resources only in one dedicated resource group.
2. Configure Azure cost alerts before running workloads.
3. Delete the resource group after the defense if the project no longer needs hosting.
4. Do not assume free, F1, or serverless availability in every subscription or region.
5. Recalculate actual cost from the Azure pricing calculator and Azure Cost Management before provisioning.

## Not claimed

This document is a planning summary, not evidence of a deployed invoice or configured Azure budget. Actual values must be entered from the Azure Portal.
