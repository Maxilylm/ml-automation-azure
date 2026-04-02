---
name: azure-status
description: "Check Azure resource status: ML endpoints, training jobs, compute targets, Synapse pools, storage, and cost summary with optimization recommendations."
aliases: [azure resources, azure check, azure costs, azure dashboard, azure monitor]
extends: ml-automation
user_invocable: true
---

# Azure Status

Display a comprehensive status dashboard for all Azure ML resources. Covers online/batch endpoints health, training job progress, compute cluster utilization, storage account metrics, Synapse pool status, and cost analysis with spend trends and savings opportunities. Flags idle resources and recommends optimizations.

## When to Use

- You want a quick overview of all Azure ML resources in a workspace before starting new work.
- You need to check whether training jobs have completed or endpoints are healthy.
- You want to identify idle compute clusters or underutilized endpoints to reduce costs.
- You need a cost summary with spend trends and savings recommendations.

## Workflow

1. **Env Check** -- Verify workspace credentials and Azure Management SDK availability.
2. **ML Endpoints** -- List all online and batch endpoints with health status, traffic allocation, and last-invoked timestamps.
3. **Jobs** -- List recent training jobs with status, duration, compute target, and primary metric.
4. **Compute** -- List compute clusters and instances with provisioning state, current node counts, and idle-time flags.
5. **Storage** -- Report storage account metrics: container count, total size, last-modified dates.
6. **Cost Summary** -- Aggregate resource costs, highlight top spenders, surface spend trends, and recommend optimizations (scale-down, auto-pause, reserved instances).

## Report Bus Integration

Agents write structured JSON reports via `save_agent_report()`:

- **azure-reviewer** -- endpoint statuses, job summaries, compute utilization, storage metrics, cost breakdown, optimization recommendations.

## Full Specification

Usage: `/azure-status [--workspace <name>] [--include endpoints,jobs,compute,storage,synapse,costs]`

See `commands/azure-status.md` for the complete workflow.
