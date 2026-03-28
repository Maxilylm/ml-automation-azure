# ml-automation-azure

Azure ML platform extension for [ml-automation](https://github.com/Maxilylm/ml-automation-core).

## Prerequisites

- [ml-automation](https://github.com/Maxilylm/ml-automation-core) core plugin (>= v1.8.0)
- Claude Code CLI
- Azure CLI (`az`) installed and authenticated, or service principal credentials
- Azure subscription with ML workspace provisioned

## Installation

```bash
claude plugin add /path/to/ml-automation-azure
```

## What's Included

### Agents

| Agent | Purpose | Hooks Into |
|---|---|---|
| `azure-ml-engineer` | Azure ML workspace, training jobs, pipelines, model registry, managed endpoints | `before-deploy` |
| `azure-data-engineer` | Synapse Analytics, Azure Blob/Data Lake, Azure Data Factory pipelines | `after-init` |
| `azure-deployer` | Deploy to Azure ML managed endpoints, Azure Functions, ACI/AKS | *(direct invocation)* |
| `azure-reviewer` | Review Azure configurations for cost, security, best practices | `after-evaluation` |

### Commands

| Command | Purpose |
|---|---|
| `/azure-connect` | Configure Azure credentials (service principal, CLI login, managed identity) |
| `/azure-coldstart` | Full Azure ML workflow (Blob -> Azure ML -> deploy) |
| `/azure-train` | Train on Azure ML (AutoML, custom training, hyperparameter sweep) |
| `/azure-deploy` | Deploy to managed endpoint, Azure Functions, or ACI/AKS |
| `/azure-synapse` | Generate and execute Synapse SQL / Spark jobs |
| `/azure-data` | Manage Azure Blob/Data Lake storage (upload, download, catalog) |
| `/azure-status` | Check Azure resources (ML endpoints, training jobs, Synapse pools, costs) |

## Getting Started

```bash
# Configure Azure credentials
/azure-connect --method cli

# Full Azure ML workflow
/azure-coldstart ./data/ --workspace my-ml-workspace --compute gpu-cluster

# Train on Azure ML
/azure-train ./src/train.py --compute gpu-cluster --experiment my-experiment --sweep

# Deploy model to managed endpoint
/azure-deploy --target managed-endpoint --model my-model:1 --instance-type Standard_DS3_v2

# Run Synapse query
/azure-synapse "SELECT * FROM sales WHERE year = 2025" --pool my-sql-pool

# Manage blob storage
/azure-data upload ./data/ --container training-data --account mystorage

# Check resource status and costs
/azure-status --workspace my-ml-workspace --include costs
```

## How It Integrates

When installed alongside the core plugin:

1. **Automatic routing** -- Tasks mentioning Azure ML, Synapse, Azure Blob, or Azure deployment are routed to Azure agents
2. **Core workflow hooks** -- When running `/team-coldstart`:
   - `azure-data-engineer` fires at `after-init` to detect and configure Azure data sources
   - `azure-ml-engineer` fires at `before-deploy` to set up Azure ML training infrastructure
   - `azure-reviewer` fires at `after-evaluation` to review Azure configurations
3. **Core agent reuse** -- Commands use eda-analyst, developer, ml-theory-advisor from core

## License

MIT
