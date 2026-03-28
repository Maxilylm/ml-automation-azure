---
name: azure-train
description: "Train models on Azure ML compute. Supports AutoML, custom training scripts, and hyperparameter sweep jobs with Bayesian optimization."
aliases: [azure training, azure automl, azure sweep, azure ml train]
extends: ml-automation
user_invocable: true
---

# Azure Train

Submit and manage training jobs on Azure ML compute targets. Supports AutoML (classification, regression, forecasting), custom training scripts with any framework, and hyperparameter sweep jobs with Bayesian/Random/Grid search. Includes experiment tracking, model registration, and cost estimation.

## Full Specification

See `commands/azure-train.md` for the complete workflow.
