---
name: azure-data
description: "Manage Azure Blob/Data Lake storage operations. Upload, download, list, catalog, and profile data assets with schema inference."
aliases: [azure storage, azure blob, data lake, azure upload, azure download]
extends: ml-automation
user_invocable: true
---

# Azure Data

Manage data in Azure Blob Storage and Data Lake. Supports upload (with parallel chunked upload for large files), download, listing, data cataloging (schema inference and Azure ML data asset registration), and data profiling (statistics, null rates, distributions, anomaly detection).

## When to Use

- You need to upload local files or directories to Azure Blob Storage before training.
- You want to download datasets or model artifacts from Azure storage to the local machine.
- You need to catalog a storage container by inferring schemas and registering Azure ML data assets.
- You want a quick data profile (row counts, null rates, distributions) of a remote dataset.

## Workflow

1. **Env Check** -- Verify Azure Storage SDK, credentials, and target storage account accessibility.
2. **Action Execution** -- Run the requested action (upload, download, list, catalog, or profile). For uploads, detect format, apply chunked parallel transfer for large files, and register the data asset. For downloads, stream blobs to the specified local path.

## Report Bus Integration

Agents write structured JSON reports via `save_agent_report()`:

- **azure-data-engineer** -- action performed, blob URIs, file sizes, row/column counts, data asset name, profile statistics.

## Full Specification

Usage: `/azure-data <action> <path> [--container <name>] [--format csv|parquet|delta]`

See `commands/azure-data.md` for the complete workflow.
