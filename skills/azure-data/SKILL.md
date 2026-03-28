---
name: azure-data
description: "Manage Azure Blob/Data Lake storage operations. Upload, download, list, catalog, and profile data assets with schema inference."
aliases: [azure storage, azure blob, data lake, azure upload, azure download]
extends: ml-automation
user_invocable: true
---

# Azure Data

Manage data in Azure Blob Storage and Data Lake. Supports upload (with parallel chunked upload for large files), download, listing, data cataloging (schema inference and Azure ML data asset registration), and data profiling (statistics, null rates, distributions, anomaly detection).

## Full Specification

See `commands/azure-data.md` for the complete workflow.
