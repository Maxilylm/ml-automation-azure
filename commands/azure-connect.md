# /azure-connect

Configure Azure credentials and verify connectivity to Azure services.

## Usage

```
/azure-connect [--method cli|service-principal|managed-identity] [--subscription <id>] [--resource-group <name>] [--workspace <name>]
```

- `--method`: authentication method (default: cli)
- `--subscription`: Azure subscription ID
- `--resource-group`: resource group name
- `--workspace`: Azure ML workspace name

## Workflow

### Stage 0: Environment Check

1. Check if `ml_utils.py` exists in `src/` — if missing, copy from core plugin (`~/.claude/plugins/*/templates/ml_utils.py`)
2. Check if `azure_utils.py` exists in `src/` — if missing, copy from this plugin's `templates/azure_utils.py`
3. Check if Azure CLI is installed (`az --version`)
4. Check for existing Azure configuration (`.azureml/config.json`, environment variables)

### Stage 1: Authentication

Based on `--method`:

**CLI Login:**
1. Check if already logged in (`az account show`)
2. If not logged in, prompt for `az login`
3. List available subscriptions
4. Set active subscription (`az account set --subscription <id>`)

**Service Principal:**
1. Check for environment variables: `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`
2. If missing, prompt user to set them
3. Authenticate via `azure.identity.ClientSecretCredential`
4. Verify access to target subscription

**Managed Identity:**
1. Check if running on Azure (VM, App Service, AKS)
2. Authenticate via `azure.identity.ManagedIdentityCredential`
3. Verify access to target subscription

### Stage 2: Workspace Configuration

1. If `--workspace` provided:
   - Verify workspace exists in subscription/resource group
   - Create `.azureml/config.json` with workspace details
2. If not provided:
   - List available ML workspaces in subscription
   - Auto-detect from existing `.azureml/config.json`
3. Test workspace connectivity (`MLClient` instantiation)

### Stage 3: Service Verification

1. Verify access to each Azure service:
   - Azure ML workspace (list compute targets)
   - Azure Storage (list containers in default storage)
   - Azure Key Vault (list secrets — access only, not values)
2. Report connectivity status for each service
3. Flag any permission issues

### Stage 4: Report

```python
from ml_utils import save_agent_report
save_agent_report("azure-ml-engineer", {
    "status": "completed",
    "auth_method": method,
    "subscription": subscription_id,
    "resource_group": resource_group,
    "workspace": workspace_name,
    "services": {
        "ml_workspace": "connected",
        "storage": "connected",
        "key_vault": "connected"
    },
    "compute_targets": compute_list,
    "recommendations": recommendations
})
```

Print: authentication method, subscription, workspace, service connectivity table.
