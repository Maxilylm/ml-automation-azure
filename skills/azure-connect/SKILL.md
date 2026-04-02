---
name: azure-connect
description: "Configure Azure credentials and verify connectivity to Azure ML workspace, storage, and Key Vault. Supports CLI, service principal, and managed identity authentication."
aliases: [azure login, azure auth, azure credentials, connect azure]
extends: ml-automation
user_invocable: true
---

# Azure Connect

Configure Azure authentication and verify connectivity to Azure services. Supports three authentication methods: Azure CLI login, service principal credentials, and managed identity. Validates access to Azure ML workspace, storage accounts, and Key Vault after authentication.

## When to Use

- You are starting a new session and need to authenticate against Azure before running any other azure command.
- You want to switch between authentication methods (CLI, service principal, managed identity).
- You need to verify that existing credentials still have access to the target workspace and storage.

## Workflow

1. **Env Check** -- Confirm Azure CLI is installed, SDK packages are available, and required environment variables (if using service principal) are set.
2. **Authentication** -- Authenticate using the selected method: invoke `az login` for CLI, build a `ClientSecretCredential` for service principal, or instantiate `ManagedIdentityCredential`.
3. **Workspace Validation** -- Connect to the target Azure ML workspace, list storage accounts, and optionally verify Key Vault access. Report success or surface specific permission errors.

## Report Bus Integration

Agents write structured JSON reports via `save_agent_report()`:

- **azure-ml-engineer** -- subscription ID, workspace name, resource group, auth method, accessible services list.

## Full Specification

Usage: `/azure-connect [--method cli|service-principal|managed-identity] [--subscription <id>]`

See `commands/azure-connect.md` for the complete workflow.
