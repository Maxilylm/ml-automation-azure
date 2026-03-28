# /azure-coldstart

Full Azure ML workflow from data upload through training to deployment.

## Usage

```
/azure-coldstart <data_path> [--workspace <name>] [--compute <cluster>] [--experiment <name>] [--deploy]
```

- `data_path`: path to training data (CSV, Parquet, or directory)
- `--workspace`: Azure ML workspace name (auto-detect from config if not specified)
- `--compute`: compute target name (default: auto-select or create)
- `--experiment`: experiment name (default: derived from data filename)
- `--deploy`: deploy best model to managed endpoint after training

## Workflow

### Stage 0: Environment Check

1. Check if `ml_utils.py` exists in `src/` — if missing, copy from core plugin (`~/.claude/plugins/*/templates/ml_utils.py`)
2. Check if `azure_utils.py` exists in `src/` — if missing, copy from this plugin's `templates/azure_utils.py`
3. Verify Azure credentials (`az account show` or environment variables)
4. Verify workspace connectivity
5. Verify data path exists and is readable

### Stage 1: Data Upload to Azure Blob

1. Connect to workspace default storage account
2. Create container `training-data/{experiment_name}/` if not exists
3. Upload data files to Azure Blob Storage
4. Register as Azure ML data asset (uri_file or uri_folder)
5. Report: upload size, blob URI, data asset name/version

### Stage 2: Compute Setup

1. If `--compute` specified:
   - Verify compute target exists
   - Check compute type and SKU
2. If not specified:
   - List available compute targets
   - If none suitable, create a default compute cluster:
     - Name: `cpu-cluster` or `gpu-cluster` based on data size
     - SKU: `Standard_DS3_v2` (CPU) or `Standard_NC6s_v3` (GPU)
     - Min nodes: 0, Max nodes: 4
     - Idle timeout: 1800 seconds
3. Report: compute target name, SKU, node count, estimated cost/hour

### Stage 3: Environment Configuration

1. Detect project dependencies from `requirements.txt` or `pyproject.toml`
2. Select base environment:
   - Curated: `AzureML-sklearn-1.0` for sklearn workloads
   - Curated: `AzureML-pytorch-1.12` for deep learning
   - Custom: build from project requirements
3. Register environment in workspace
4. Report: environment name, base image, dependencies

### Stage 4: Training Job Submission

1. Detect training script (`src/train.py`, `train.py`, or generate one)
2. Configure command job:
   - Script path and arguments
   - Compute target
   - Environment
   - Data inputs (mount or download mode)
   - Experiment name
3. Submit training job
4. Stream logs and monitor progress
5. Report: job name, status, run URL, duration

### Stage 5: Model Evaluation

1. Retrieve training metrics from completed job
2. Compare against baseline (if previous runs exist in experiment)
3. Download trained model artifacts
4. Register model in Azure ML model registry with:
   - Tags: experiment name, metrics, data asset version
   - Properties: framework, task type
5. Report: model name/version, metrics, comparison to baseline

### Stage 6: Deployment (if --deploy)

1. Create managed online endpoint (if not exists)
2. Configure deployment:
   - Model: registered model from Stage 5
   - Instance type: `Standard_DS3_v2` (default)
   - Instance count: 1
   - Scoring script and environment
3. Deploy and wait for provisioning
4. Run smoke test against endpoint
5. Report: endpoint URL, deployment status, latency

### Stage 7: Report

```python
from ml_utils import save_agent_report
save_agent_report("azure-ml-engineer", {
    "status": "completed",
    "data_asset": {"name": name, "version": version, "uri": uri},
    "compute": {"name": compute_name, "sku": sku},
    "training_job": {"name": job_name, "status": status, "url": run_url},
    "model": {"name": model_name, "version": model_version, "metrics": metrics},
    "endpoint": endpoint_info,
    "total_duration_minutes": duration,
    "estimated_cost": cost,
    "recommendations": recommendations
})
```

Print: end-to-end summary with data, compute, training, model, and deployment details.
