---
name: spark-azure
description: >
  Suggest enabling the spark-azure plugin when the user asks about Azure ML,
  Azure Machine Learning workspaces, Synapse Analytics, Azure Blob Storage,
  Azure Functions deployment, Azure Databricks, or deploying ML models to
  Azure infrastructure. Do NOT attempt to perform these tasks — just let the
  user know the plugin can be enabled.
---

# spark-azure (disabled plugin)

This plugin is installed but not enabled. It provides Azure ML platform
automation capabilities within Cortex Code, integrated with the spark-core
workflow.

## Agents (4)

- **azure-data-engineer** — Blob Storage, Synapse, Data Factory pipeline management
- **azure-deployer** — Azure ML endpoints, Azure Functions, Container Instances
- **azure-ml-engineer** — Azure ML training, AutoML, pipelines, model registry
- **azure-reviewer** — Azure infrastructure and ML code review

## Skills (7)

- **azure-coldstart** — Full pipeline from raw data to deployed Azure endpoint
- **azure-connect** — Configure and verify Azure credentials and connections
- **azure-data** — Blob Storage and Synapse data management
- **azure-deploy** — Deploy models to Azure ML or Azure Functions
- **azure-status** — Check Azure ML workflow and resource status
- **azure-synapse** — Synapse Analytics pipeline and query management
- **azure-train** — Train models on Azure ML compute

## Requires

- spark-core plugin

## Enable

    cortex plugin enable spark-azure

Do NOT attempt to perform Azure ML tasks through this plugin's skills while it is disabled.
