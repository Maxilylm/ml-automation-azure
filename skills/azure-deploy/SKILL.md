---
name: azure-deploy
description: "Deploy ML models to Azure ML managed endpoints, Azure Functions, ACI, or AKS. Includes scoring script generation and smoke testing."
aliases: [azure deployment, azure endpoint, azure serve, azure publish model]
extends: ml-automation
user_invocable: true
---

# Azure Deploy

Deploy registered models to Azure production infrastructure. Supports Azure ML managed online endpoints (with blue/green deployments), Azure Functions (serverless), Azure Container Instances (dev/test), and Azure Kubernetes Service (production). Generates scoring scripts, configures autoscaling, and runs deployment validation.

## When to Use

- You have a registered model in Azure ML and need to expose it as a REST endpoint.
- You want to set up blue/green deployments with traffic splitting for safe rollouts.
- You need a serverless deployment via Azure Functions for low-traffic or event-driven inference.
- You want to deploy to AKS for high-throughput production workloads with autoscaling.

## Workflow

1. **Env Check** -- Verify Azure ML SDK, workspace credentials, and that the target model exists in the registry.
2. **Scoring Script Generation** -- Generate or validate the scoring script (`score.py`) with `init()` and `run()` entry points matching the model's input schema.
3. **Deployment** -- Create or update the endpoint on the selected target (managed endpoint, Azure Functions, ACI, or AKS). Configure instance type, instance count, and traffic routing.
4. **Smoke Test** -- Send a sample request to the live endpoint, verify the response schema, and report latency and status.

## Report Bus Integration

Agents write structured JSON reports via `save_agent_report()`:

- **azure-deployer** -- endpoint name, scoring URI, deployment target, instance type, smoke-test result, latency.

## Full Specification

Usage: `/azure-deploy [--target managed-endpoint|azure-functions|aci|aks] [--model <name:version>]`

See `commands/azure-deploy.md` for the complete workflow.
