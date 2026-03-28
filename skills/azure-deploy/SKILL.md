---
name: azure-deploy
description: "Deploy ML models to Azure ML managed endpoints, Azure Functions, ACI, or AKS. Includes scoring script generation and smoke testing."
aliases: [azure deployment, azure endpoint, azure serve, azure publish model]
extends: ml-automation
user_invocable: true
---

# Azure Deploy

Deploy registered models to Azure production infrastructure. Supports Azure ML managed online endpoints (with blue/green deployments), Azure Functions (serverless), Azure Container Instances (dev/test), and Azure Kubernetes Service (production). Generates scoring scripts, configures autoscaling, and runs deployment validation.

## Full Specification

See `commands/azure-deploy.md` for the complete workflow.
