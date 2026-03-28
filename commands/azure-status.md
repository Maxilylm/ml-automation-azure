# /azure-status

Check Azure resource status including ML endpoints, training jobs, Synapse pools, and costs.

## Usage

```
/azure-status [--workspace <name>] [--include endpoints,jobs,compute,storage,synapse,costs]
```

- `--workspace`: Azure ML workspace name (default: auto-detect)
- `--include`: comma-separated list of resource categories (default: all)

## Workflow

### Stage 0: Environment Check

1. Check if `ml_utils.py` exists in `src/` — if missing, copy from core plugin (`~/.claude/plugins/*/templates/ml_utils.py`)
2. Check if `azure_utils.py` exists in `src/` — if missing, copy from this plugin's `templates/azure_utils.py`
3. Verify Azure credentials
4. Verify workspace connectivity

### Stage 1: ML Endpoints Status

1. List all online endpoints:
   - Name, provisioning state, traffic allocation
   - Instance type, instance count
   - Authentication method
   - Last request timestamp
2. List all batch endpoints:
   - Name, status, default deployment
3. Health check each endpoint:
   - Invoke health probe
   - Report response time
4. Flag: unhealthy endpoints, over-provisioned instances, idle endpoints

### Stage 2: Training Jobs Status

1. List recent jobs (last 20):
   - Name, status (running, completed, failed, cancelled)
   - Experiment name, compute target
   - Start time, duration, estimated remaining time (for running)
   - Primary metric value (for completed)
2. List active sweep jobs with trial progress
3. Flag: failed jobs, long-running jobs, stuck jobs

### Stage 3: Compute Status

1. List compute targets:
   - Compute clusters: name, SKU, min/max/current nodes, state
   - Compute instances: name, SKU, state (running/stopped), last active
   - Serverless compute: availability
2. Check auto-shutdown policies
3. Flag: idle compute (running but no jobs), missing auto-shutdown, over-provisioned clusters

### Stage 4: Storage Status

1. List registered datastores:
   - Name, type (blob, Data Lake, SQL), URI
   - Default storage account details
2. Check storage account metrics:
   - Total size by container
   - Blob count
   - Access tier distribution
3. Flag: large containers, unused datastores, hot-tier data that could be cooled

### Stage 5: Synapse Status (if applicable)

1. Check Synapse workspace connectivity
2. List pools:
   - SQL pools: name, status (online/paused), performance level
   - Spark pools: name, node count, auto-scale settings
3. List recent pipeline runs (last 10)
4. Flag: running pools with no active queries, failed pipelines

### Stage 6: Cost Summary

1. Query Azure Cost Management API:
   - Current billing period spend
   - Spend by service (ML, Storage, Compute, Synapse)
   - Spend trend (daily for last 7 days)
   - Projected month-end cost
2. Identify top cost drivers
3. Recommend cost optimizations:
   - Spot instances for training
   - Reserved instances for endpoints
   - Storage tier optimization
   - Idle resource cleanup

### Stage 7: Report

```python
from ml_utils import save_agent_report
save_agent_report("azure-ml-engineer", {
    "status": "completed",
    "endpoints": endpoint_summary,
    "jobs": job_summary,
    "compute": compute_summary,
    "storage": storage_summary,
    "synapse": synapse_summary,
    "costs": {
        "current_period": current_spend,
        "projected_month": projected,
        "top_services": top_services,
        "savings_opportunities": savings
    },
    "alerts": alerts,
    "recommendations": recommendations
})
```

Print: resource status dashboard with endpoints, jobs, compute, storage, costs, and alerts.
