# spark-azure — Cortex Code Extension

Azure ML platform automation. Azure ML training, Synapse Analytics, Azure Blob Storage, Azure Functions deployment, and Azure ML infrastructure. Requires spark-core installed.

## Available Agents

| Agent | When to use |
|---|---|
| `azure-data-engineer` | User wants to work with Synapse Analytics, Azure Blob Storage, Azure Data Factory, or build Azure data pipelines |
| `azure-ml-engineer` | User wants to train models on Azure ML, use AutoML, or run distributed training on Azure compute |
| `azure-deployer` | User wants to deploy to Azure ML endpoints, Azure Functions, or Azure Container Instances |
| `azure-reviewer` | User wants cost optimization, security review, or Azure ML best practices |

## Available Skills

| Skill | Trigger |
|---|---|
| `/azure-connect` | "connect to Azure", "configure Azure credentials", "set up Azure ML workspace" |
| `/azure-coldstart` | "full Azure ML workflow", "end to end on Azure", "Azure ML coldstart" |
| `/azure-data` | "manage Azure Blob data", "Azure Data Factory pipeline", "Synapse query" |
| `/azure-synapse` | "Azure Synapse", "Synapse Analytics", "Synapse SQL pool", "Synapse Spark" |
| `/azure-train` | "train on Azure ML", "Azure ML training job", "AutoML on Azure" |
| `/azure-deploy` | "deploy to Azure ML", "Azure Functions deployment", "Azure Container Instance" |
| `/azure-status` | "Azure resource status", "list Azure ML jobs", "check Azure storage" |

## Routing

- Synapse, Blob Storage, Data Factory → `azure-data-engineer`
- Azure ML training, AutoML → `azure-ml-engineer`
- Azure ML endpoints, Functions, ACI → `azure-deployer`
- Cost, security, best practices → `azure-reviewer`
- Fallback → spark-core orchestrator
