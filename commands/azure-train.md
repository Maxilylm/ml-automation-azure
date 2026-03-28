# /azure-train

Train models on Azure ML compute with support for AutoML, custom training, and hyperparameter sweeps.

## Usage

```
/azure-train <script_or_data> [--compute <cluster>] [--experiment <name>] [--mode automl|custom|sweep] [--sweep]
```

- `script_or_data`: training script path (custom mode) or data path (AutoML mode)
- `--compute`: compute target name (default: auto-select)
- `--experiment`: experiment name
- `--mode`: training mode (default: auto-detect from input)
- `--sweep`: enable hyperparameter sweep (adds sweep config to custom training)

## Workflow

### Stage 0: Environment Check

1. Check if `ml_utils.py` exists in `src/` — if missing, copy from core plugin (`~/.claude/plugins/*/templates/ml_utils.py`)
2. Check if `azure_utils.py` exists in `src/` — if missing, copy from this plugin's `templates/azure_utils.py`
3. Verify Azure credentials and workspace connectivity
4. Verify script or data file exists

### Stage 1: Training Mode Detection

1. If `--mode` specified, use that mode
2. If input is a `.py` file: custom training
3. If input is a data file (CSV, Parquet): AutoML
4. If `--sweep` flag: sweep mode wrapping custom training
5. Report: detected mode, input type

### Stage 2: AutoML Configuration (if mode=automl)

1. Load and analyze data:
   - Detect task type (classification, regression, time-series forecasting)
   - Identify target column (last column or user-specified)
   - Profile features (numeric, categorical, datetime)
2. Configure AutoML job:
   - Task type and primary metric
   - Training/validation split (80/20)
   - Allowed models (or all)
   - Timeout and max trials
   - Featurization settings
3. Submit AutoML job
4. Monitor trials and intermediate results

### Stage 3: Custom Training Configuration (if mode=custom)

1. Analyze training script for:
   - Framework detection (sklearn, pytorch, tensorflow, xgboost)
   - Command-line arguments
   - Data loading patterns
   - Model output patterns
2. Configure command job:
   - Script and arguments
   - Compute target and node count
   - Environment (auto-detect from imports)
   - Data inputs with mount/download mode
   - Output paths for model artifacts
3. Submit training job
4. Stream logs in real-time

### Stage 4: Hyperparameter Sweep (if mode=sweep or --sweep)

1. Detect hyperparameters from training script arguments
2. Configure sweep job:
   - Search space per parameter (choice, uniform, loguniform, normal)
   - Sampling method: Bayesian (default), Random, Grid
   - Primary metric and goal (maximize/minimize)
   - Early termination policy (Bandit or MedianStopping)
   - Max total trials and concurrent trials
3. Submit sweep job
4. Monitor trial progress and best metrics
5. Report: best trial parameters and metrics

### Stage 5: Results and Model Registration

1. Retrieve completed job metrics
2. Download model artifacts from best run
3. Register model in Azure ML model registry:
   - Name: `{experiment}-best`
   - Tags: metrics, hyperparameters, training mode
   - Framework and task metadata
4. Generate model card with training details

### Stage 6: Report

```python
from ml_utils import save_agent_report
save_agent_report("azure-ml-engineer", {
    "status": "completed",
    "mode": training_mode,
    "experiment": experiment_name,
    "compute": compute_name,
    "job": {"name": job_name, "status": "completed", "url": run_url, "duration_min": duration},
    "best_metrics": best_metrics,
    "best_params": best_params,
    "model": {"name": model_name, "version": version},
    "trials": trial_count,
    "recommendations": recommendations
})
```

Print: training mode, job URL, best metrics, registered model, next steps.
