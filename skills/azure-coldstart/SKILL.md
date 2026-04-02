---
name: azure-coldstart
description: "Full Azure ML workflow from data upload to training to deployment. Upload to Blob, train on Azure ML compute, register model, deploy to managed endpoint."
aliases: [azure workflow, azure end to end, azure ml pipeline, azure full pipeline]
extends: ml-automation
user_invocable: true
---

# Azure Coldstart

Run the complete Azure ML workflow end-to-end: upload training data to Azure Blob Storage, configure compute targets, submit training jobs (AutoML or custom), register the best model, and optionally deploy to a managed online endpoint. Handles workspace setup, environment configuration, and cost estimation.

## When to Use

- You have a dataset and want a trained, registered (and optionally deployed) model on Azure with a single command.
- You are onboarding a new ML project onto Azure ML and need the full pipeline scaffolded.
- You want to benchmark Azure ML compute options against a local training baseline.
- You need an end-to-end audit trail from raw data to production endpoint.

## Workflow

1. **Env Check** -- Verify Azure CLI, SDK packages, and workspace credentials. Fail fast if prerequisites are missing.
2. **Blob Upload** -- Upload the training dataset to Azure Blob Storage, register it as an Azure ML data asset, and record the URI.
3. **Azure ML Training** -- Detect or accept training mode (AutoML, custom script, or sweep). Submit the job to the specified compute cluster and monitor until completion.
4. **Evaluation** -- Pull metrics from the completed run, compare against any baseline, and generate an evaluation summary.
5. **Model Registration** -- Register the best model in the Azure ML model registry with tags, metrics, and lineage metadata.
6. **Deploy** (optional, `--deploy` flag) -- Create or update a managed online endpoint, route traffic, and run a smoke test to confirm the endpoint is live.

## Report Bus Integration

Agents write structured JSON reports via `save_agent_report()`:

- **azure-data-engineer** -- blob upload URI, data asset name, row/column counts.
- **azure-ml-engineer** -- job name, run metrics, model name/version, compute cost.
- **azure-deployer** -- endpoint name, scoring URI, smoke-test result.

## Full Specification

Usage: `/azure-coldstart <data_path> [--workspace <name>] [--compute <cluster>] [--deploy]`

See `commands/azure-coldstart.md` for the complete workflow.
