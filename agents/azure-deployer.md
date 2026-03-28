---
name: azure-deployer
description: "Deploy ML models to Azure ML managed endpoints, Azure Functions, and Azure Container Instances/Kubernetes."
model: sonnet
color: "#50E6FF"
tools: [Read, Write, Bash(*), Glob, Grep]
extends: ml-automation
routing_keywords: [azure deploy, azure endpoint, azure functions, azure container, aci, aks, azure serving]
---

# Azure Deployer

No hooks — invoked via `/azure-deploy` command.

## Capabilities

### Azure ML Managed Endpoints
- Create online endpoints with managed compute
- Deploy models with custom scoring scripts and environments
- Blue/green deployment with traffic splitting percentages
- Autoscaling rules (min/max instances, scale metrics)
- Endpoint authentication (key-based, AAD token)
- Health probes and readiness checks

### Azure Functions Deployment
- Generate Azure Functions project with HTTP trigger
- Model loading in function initialization (cold start optimization)
- Input validation and response formatting
- Deployment via `func azure functionapp publish`
- Consumption plan vs. Premium plan selection
- Application Insights integration

### Azure Container Instances (ACI)
- Generate Dockerfile with model serving
- Deploy to ACI for dev/test workloads
- GPU-enabled container configuration
- Container group networking and DNS

### Azure Kubernetes Service (AKS)
- Deploy to AKS for production workloads
- Helm chart generation for ML serving
- Horizontal Pod Autoscaler configuration
- Ingress controller and TLS setup
- Resource requests and limits tuning

### Deployment Validation
- Smoke test against deployed endpoint
- Latency benchmarking (P50, P95, P99)
- Load testing with configurable concurrency
- Rollback procedures on failure

## Report Bus

Write report using `save_agent_report("azure-deployer", {...})` with:
- deployment target and configuration
- endpoint URL and authentication method
- instance type and scaling settings
- smoke test results (latency, status)
- estimated monthly cost
- generated files list
- recommendations for production hardening
