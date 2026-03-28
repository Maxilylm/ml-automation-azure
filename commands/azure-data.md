# /azure-data

Manage Azure Blob Storage and Data Lake operations (upload, download, catalog).

## Usage

```
/azure-data <action> <path> [--container <name>] [--account <storage_account>] [--format csv|parquet|delta]
```

- `action`: `upload`, `download`, `list`, `catalog`, `profile`
- `path`: local path (for upload) or blob path (for download)
- `--container`: Azure Blob container name
- `--account`: Azure Storage account name (default: workspace default storage)
- `--format`: data format hint for catalog/profile operations

## Workflow

### Stage 0: Environment Check

1. Check if `ml_utils.py` exists in `src/` — if missing, copy from core plugin (`~/.claude/plugins/*/templates/ml_utils.py`)
2. Check if `azure_utils.py` exists in `src/` — if missing, copy from this plugin's `templates/azure_utils.py`
3. Verify Azure credentials
4. Verify storage account access

### Stage 1: Upload (if action=upload)

1. Validate local path exists
2. Connect to storage account
3. Create container if not exists
4. Upload files:
   - Single file: upload directly
   - Directory: upload all files recursively with path preservation
   - Large files (> 256MB): use block blob upload with parallel chunks
5. Set blob metadata (upload timestamp, source path, content type)
6. Report: files uploaded, total size, blob URIs

### Stage 2: Download (if action=download)

1. Connect to storage account and container
2. List matching blobs (supports glob patterns)
3. Download files:
   - Single blob: download to specified local path
   - Directory/prefix: download all matching blobs with path structure
   - Large files: parallel chunk download
4. Verify integrity (size and MD5 check)
5. Report: files downloaded, total size, local paths

### Stage 3: List (if action=list)

1. Connect to storage account
2. List containers (if no `--container` specified)
3. List blobs in container (with prefix filtering):
   - Name, size, last modified, content type, access tier
4. Display in table format with total count and size

### Stage 4: Catalog (if action=catalog)

1. Scan storage for data assets:
   - Detect file formats (CSV, Parquet, Delta, JSON, Avro)
   - Infer schemas from sample files
   - Count rows and columns per dataset
2. Register data assets in Azure ML workspace:
   - Name derived from blob path
   - Version auto-incremented
   - URI reference to storage location
3. Generate data catalog report:
   - Dataset inventory with schema summaries
   - Storage tier distribution
   - Size breakdown by format

### Stage 5: Profile (if action=profile)

1. Load data sample (first 10K rows for large datasets)
2. Compute profiling statistics:
   - Column types, null rates, unique counts
   - Numeric: min, max, mean, std, percentiles
   - Categorical: top values, cardinality
   - Temporal: range, gaps, frequency
3. Generate data quality report:
   - Missing value heatmap (text-based)
   - Distribution summaries
   - Anomaly flags (high nulls, low cardinality, constant columns)

### Stage 6: Report

```python
from ml_utils import save_agent_report
save_agent_report("azure-data-engineer", {
    "status": "completed",
    "action": action,
    "storage_account": account,
    "container": container,
    "files_processed": file_count,
    "total_size_mb": total_size,
    "data_assets": registered_assets,
    "profile_summary": profile_stats,
    "recommendations": recommendations
})
```

Print: action summary, files processed, storage details, data asset registrations.
