# /azure-deploy

Deploy ML models to Azure ML managed endpoints, Azure Functions, or ACI/AKS.

## Usage

```
/azure-deploy [--target managed-endpoint|azure-functions|aci|aks] [--model <name:version>] [--instance-type <sku>] [--instances 1]
```

- `--target`: deployment target (default: managed-endpoint)
- `--model`: registered model name and version (auto-detect from latest if not specified)
- `--instance-type`: compute SKU (default varies by target)
- `--instances`: number of instances (default: 1)

## Workflow

### Stage 0: Environment Check

1. Check if `ml_utils.py` exists in `src/` — if missing, copy from core plugin (`~/.claude/plugins/*/templates/ml_utils.py`)
2. Check if `azure_utils.py` exists in `src/` — if missing, copy from this plugin's `templates/azure_utils.py`
3. Verify Azure credentials and workspace connectivity
4. Verify model exists in registry (or detect latest)
5. Check existing endpoints for the model

### Stage 1: Scoring Script Generation

1. Analyze registered model:
   - Framework (sklearn, pytorch, tensorflow, xgboost, MLflow)
   - Input schema (from model signature or training data)
   - Output format
2. Generate `src/score.py`:
   - `init()` — load model, initialize dependencies
   - `run(raw_data)` — parse input, predict, format output
   - Error handling and logging
3. Generate `src/score_config.json` with model-specific settings
4. If MLflow model: use built-in MLflow deployment (no custom scoring script needed)

### Stage 2: Managed Endpoint Deployment (if target=managed-endpoint)

1. Create online endpoint:
   - Name: `{model_name}-endpoint`
   - Authentication: key-based (default) or AAD token
2. Configure deployment:
   - Model reference
   - Scoring script and environment
   - Instance type and count
   - Request timeout and max concurrent requests
   - Liveness and readiness probes
3. Create deployment under endpoint
4. Set traffic to 100% for new deployment
5. Wait for provisioning (poll status)

### Stage 3: Azure Functions Deployment (if target=azure-functions)

1. Generate Azure Functions project:
   - `function_app.py` with HTTP trigger
   - `requirements.txt` with model dependencies
   - `host.json` with runtime configuration
   - `local.settings.json` for local testing
2. Model loading strategy:
   - Small models (< 500MB): bundle in deployment package
   - Large models: download from Azure Blob on cold start
3. Test locally with `func start`
4. Deploy with `func azure functionapp publish <app-name>`

### Stage 4: ACI Deployment (if target=aci)

1. Generate `Dockerfile`:
   - Base image with model framework
   - Install dependencies
   - Copy model and scoring script
   - Expose port and set entrypoint
2. Build and push image to Azure Container Registry
3. Deploy to ACI:
   - CPU/memory allocation
   - GPU if needed (`--instance-type` with GPU SKU)
   - DNS name label
4. Verify container health

### Stage 5: AKS Deployment (if target=aks)

1. Verify AKS cluster exists and kubectl access
2. Generate Kubernetes manifests:
   - Deployment with model container
   - Service (LoadBalancer or ClusterIP)
   - HorizontalPodAutoscaler
   - Ingress (if cluster has ingress controller)
3. Apply manifests
4. Wait for rollout completion
5. Verify endpoint accessibility

### Stage 6: Validation

1. Run smoke test against deployed endpoint:
   - Send sample request
   - Verify response format and status code
   - Measure latency (P50, P95)
2. Run load test (10 concurrent requests)
3. Check monitoring and logging are active
4. Report: endpoint URL, latency, status

### Stage 7: Report

```python
from ml_utils import save_agent_report
save_agent_report("azure-deployer", {
    "status": "completed",
    "target": target,
    "model": {"name": model_name, "version": model_version},
    "endpoint": {"url": endpoint_url, "auth": auth_method},
    "instance_type": instance_type,
    "instance_count": instance_count,
    "smoke_test": {"status": "passed", "latency_p50_ms": p50, "latency_p95_ms": p95},
    "estimated_monthly_cost": cost,
    "generated_files": generated_files,
    "recommendations": recommendations
})
```

Print: deployment target, endpoint URL, authentication details, latency, estimated cost, next steps.
