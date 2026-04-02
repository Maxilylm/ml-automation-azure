---
name: azure-train
description: "Train models on Azure ML compute. Supports AutoML, custom training scripts, and hyperparameter sweep jobs with Bayesian optimization."
aliases: [azure training, azure automl, azure sweep, azure ml train]
extends: ml-automation
user_invocable: true
---

# Azure Train

Submit and manage training jobs on Azure ML compute targets. Supports AutoML (classification, regression, forecasting), custom training scripts with any framework, and hyperparameter sweep jobs with Bayesian/Random/Grid search. Includes experiment tracking, model registration, and cost estimation.

## When to Use

- You have a training script or dataset and want to run it on Azure ML compute instead of locally.
- You want to leverage AutoML for automatic algorithm selection and hyperparameter tuning.
- You need a hyperparameter sweep with early termination and Bayesian optimization.
- You want experiment tracking with metrics, artifacts, and lineage in Azure ML Studio.

## Workflow

1. **Env Check** -- Verify Azure ML SDK, workspace credentials, and that the target compute cluster exists and is reachable.
2. **Mode Detection** -- Determine training mode: AutoML (if a dataset is provided without a script), custom (if a script is provided), or sweep (if `--mode sweep` or sweep config is detected).
3. **Training Job** -- Submit the job to the compute cluster, stream logs, and monitor until completion. For sweep jobs, apply early termination policies and track the best trial.
4. **Model Registration** -- Register the best model from the completed run in the Azure ML model registry with metrics, tags, and framework metadata.

## Report Bus Integration

Agents write structured JSON reports via `save_agent_report()`:

- **azure-ml-engineer** -- job name, status, run metrics (accuracy, loss, etc.), model name/version, compute cost estimate, Azure ML Studio URL.

## Full Specification

Usage: `/azure-train <script_or_data> [--compute <cluster>] [--mode automl|custom|sweep]`

See `commands/azure-train.md` for the complete workflow.
