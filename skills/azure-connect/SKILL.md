---
name: azure-connect
description: "Configure Azure credentials and verify connectivity to Azure ML workspace, storage, and Key Vault. Supports CLI, service principal, and managed identity authentication."
aliases: [azure login, azure auth, azure credentials, connect azure]
extends: ml-automation
user_invocable: true
---

# Azure Connect

Configure Azure authentication and verify connectivity to Azure services. Supports three authentication methods: Azure CLI login, service principal credentials, and managed identity. Validates access to Azure ML workspace, storage accounts, and Key Vault after authentication.

## Full Specification

See `commands/azure-connect.md` for the complete workflow.
