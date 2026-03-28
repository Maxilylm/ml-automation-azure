---
name: azure-coldstart
description: "Full Azure ML workflow from data upload to training to deployment. Upload to Blob, train on Azure ML compute, register model, deploy to managed endpoint."
aliases: [azure workflow, azure end to end, azure ml pipeline, azure full pipeline]
extends: ml-automation
user_invocable: true
---

# Azure Coldstart

Run the complete Azure ML workflow end-to-end: upload training data to Azure Blob Storage, configure compute targets, submit training jobs (AutoML or custom), register the best model, and optionally deploy to a managed online endpoint. Handles workspace setup, environment configuration, and cost estimation.

## Full Specification

See `commands/azure-coldstart.md` for the complete workflow.
