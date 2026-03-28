"""
Azure utilities for the ml-automation-azure extension plugin.

Requires ml_utils.py from the ml-automation core plugin to be present
in the same directory (copied via Stage 0 of Azure commands).
"""

import os
import json
import re
from pathlib import Path
from typing import List, Dict, Optional, Any

from ml_utils import save_agent_report, load_agent_report


# --- Relevance Detection ---

AZURE_INDICATORS = {
    "azureml",
    "azure.ai.ml",
    "azure.identity",
    "azure.storage.blob",
    "azure.synapse",
    "azure.mgmt",
    "azure.keyvault",
    "azure.cosmos",
    "azure.data.tables",
    "azure.functions",
}

AZURE_ENV_VARS = [
    "AZURE_SUBSCRIPTION_ID",
    "AZURE_TENANT_ID",
    "AZURE_CLIENT_ID",
    "AZURE_CLIENT_SECRET",
    "AZURE_STORAGE_ACCOUNT",
    "AZURE_STORAGE_KEY",
    "AZURE_STORAGE_CONNECTION_STRING",
    "AZURE_ML_WORKSPACE",
    "AZURE_RESOURCE_GROUP",
    "SYNAPSE_ENDPOINT",
]

AZURE_CONFIG_PATTERNS = [
    r"Microsoft\.MachineLearningServices",
    r"Microsoft\.Storage",
    r"Microsoft\.Synapse",
    r"azurerm_",
    r"subscription_id",
    r"resource_group",
    r"workspace_name",
]


def detect_azure_relevance(project_path="."):
    """Check if project has Azure ML/data indicators for relevance gating.

    Checks: Azure SDK imports, Azure config files, environment variables,
    ARM/Bicep/Terraform templates, Azure storage URIs.

    Args:
        project_path: root directory of the project

    Returns:
        dict with 'is_azure': bool, 'indicators': list of found indicators
    """
    indicators = []
    project = Path(project_path)

    # Check for .azureml directory
    azureml_dir = project / ".azureml"
    if azureml_dir.is_dir():
        config_files = list(azureml_dir.glob("*"))
        if config_files:
            indicators.append(f".azureml/ directory with {len(config_files)} files")

    # Check for Azure config.json
    config_json = project / ".azureml" / "config.json"
    if config_json.exists():
        indicators.append("Azure ML workspace config found (.azureml/config.json)")

    # Check environment variables
    for env_var in AZURE_ENV_VARS:
        if os.environ.get(env_var):
            indicators.append(f"Environment variable: {env_var}")

    # Check requirements for Azure packages
    for req_file in ["requirements.txt", "pyproject.toml", "setup.py", "Pipfile"]:
        req_path = project / req_file
        if req_path.exists():
            content = req_path.read_text().lower()
            for pkg in AZURE_INDICATORS:
                if pkg.replace(".", "-") in content or pkg in content:
                    indicators.append(f"{pkg} in {req_file}")

    # Check Python files for Azure imports
    py_files = list(project.glob("**/*.py"))[:50]  # limit scan
    for py_file in py_files:
        try:
            content = py_file.read_text()
            for pkg in AZURE_INDICATORS:
                if f"import {pkg}" in content or f"from {pkg}" in content:
                    indicators.append(f"{pkg} import in {py_file.name}")
                    break
        except (UnicodeDecodeError, PermissionError):
            continue

    # Check for ARM templates or Bicep files
    arm_files = list(project.glob("**/*.bicep")) + list(project.glob("**/azuredeploy.json"))
    if arm_files:
        indicators.append(f"{len(arm_files)} ARM/Bicep template files")

    # Check for Terraform with Azure provider
    tf_files = list(project.glob("**/*.tf"))[:10]
    for tf_file in tf_files:
        try:
            content = tf_file.read_text()
            if "azurerm" in content:
                indicators.append(f"Terraform azurerm provider in {tf_file.name}")
                break
        except (UnicodeDecodeError, PermissionError):
            continue

    # Check for Azure storage URI patterns
    for config_file in project.glob("**/*.json"):
        if ".git" in str(config_file):
            continue
        try:
            content = config_file.read_text()
            if "abfs://" in content or "wasbs://" in content or "https://*.blob.core.windows.net" in content:
                indicators.append(f"Azure storage URI in {config_file.name}")
                break
        except (UnicodeDecodeError, PermissionError):
            continue

    return {
        "is_azure": len(indicators) > 0,
        "indicators": indicators,
    }


# --- Azure Credentials ---

def get_azure_credentials(method="default"):
    """Get Azure credentials using the specified authentication method.

    Args:
        method: 'default' (DefaultAzureCredential), 'cli', 'service_principal',
                'managed_identity'

    Returns:
        Azure credential object

    Raises:
        ImportError: if azure-identity is not installed
        ValueError: if required environment variables are missing
    """
    try:
        from azure.identity import (
            DefaultAzureCredential,
            AzureCliCredential,
            ClientSecretCredential,
            ManagedIdentityCredential,
        )
    except ImportError:
        raise ImportError(
            "azure-identity required. "
            "Install with: pip install azure-identity"
        )

    if method == "cli":
        return AzureCliCredential()
    elif method == "service_principal":
        tenant_id = os.environ.get("AZURE_TENANT_ID")
        client_id = os.environ.get("AZURE_CLIENT_ID")
        client_secret = os.environ.get("AZURE_CLIENT_SECRET")
        if not all([tenant_id, client_id, client_secret]):
            raise ValueError(
                "Service principal requires AZURE_TENANT_ID, "
                "AZURE_CLIENT_ID, and AZURE_CLIENT_SECRET environment variables"
            )
        return ClientSecretCredential(
            tenant_id=tenant_id,
            client_id=client_id,
            client_secret=client_secret,
        )
    elif method == "managed_identity":
        return ManagedIdentityCredential()
    else:
        return DefaultAzureCredential()


# --- Azure Blob Storage ---

def upload_to_blob(local_path, container_name, blob_name=None,
                   account_name=None, credential=None):
    """Upload a file or directory to Azure Blob Storage.

    Args:
        local_path: local file or directory path
        container_name: Azure Blob container name
        blob_name: target blob name (default: same as local filename)
        account_name: Azure Storage account name (or set AZURE_STORAGE_ACCOUNT)
        credential: Azure credential object (default: DefaultAzureCredential)

    Returns:
        dict with 'uploaded': list of blob URIs, 'total_size_bytes': int
    """
    try:
        from azure.storage.blob import BlobServiceClient
    except ImportError:
        raise ImportError(
            "azure-storage-blob required. "
            "Install with: pip install azure-storage-blob"
        )

    account_name = account_name or os.environ.get("AZURE_STORAGE_ACCOUNT")
    if not account_name:
        raise ValueError(
            "Storage account name required. Provide account_name or "
            "set AZURE_STORAGE_ACCOUNT environment variable"
        )

    if credential is None:
        credential = get_azure_credentials()

    account_url = f"https://{account_name}.blob.core.windows.net"
    blob_service = BlobServiceClient(account_url=account_url, credential=credential)

    # Create container if not exists
    try:
        blob_service.create_container(container_name)
    except Exception:
        pass  # container already exists

    local_path = Path(local_path)
    uploaded = []
    total_size = 0

    if local_path.is_file():
        target_name = blob_name or local_path.name
        blob_client = blob_service.get_blob_client(
            container=container_name, blob=target_name
        )
        with open(local_path, "rb") as f:
            blob_client.upload_blob(f, overwrite=True)
        size = local_path.stat().st_size
        total_size += size
        uploaded.append({
            "blob": target_name,
            "uri": f"https://{account_name}.blob.core.windows.net/{container_name}/{target_name}",
            "size_bytes": size,
        })
    elif local_path.is_dir():
        prefix = blob_name or local_path.name
        for file_path in local_path.rglob("*"):
            if file_path.is_file():
                relative = file_path.relative_to(local_path)
                target_name = f"{prefix}/{relative}"
                blob_client = blob_service.get_blob_client(
                    container=container_name, blob=target_name
                )
                with open(file_path, "rb") as f:
                    blob_client.upload_blob(f, overwrite=True)
                size = file_path.stat().st_size
                total_size += size
                uploaded.append({
                    "blob": target_name,
                    "uri": f"https://{account_name}.blob.core.windows.net/{container_name}/{target_name}",
                    "size_bytes": size,
                })
    else:
        raise FileNotFoundError(f"Path not found: {local_path}")

    return {
        "uploaded": uploaded,
        "total_size_bytes": total_size,
        "container": container_name,
        "account": account_name,
    }


def download_from_blob(blob_name, local_path, container_name,
                       account_name=None, credential=None):
    """Download a blob or prefix from Azure Blob Storage.

    Args:
        blob_name: blob name or prefix to download
        local_path: local destination path
        container_name: Azure Blob container name
        account_name: Azure Storage account name (or set AZURE_STORAGE_ACCOUNT)
        credential: Azure credential object (default: DefaultAzureCredential)

    Returns:
        dict with 'downloaded': list of local paths, 'total_size_bytes': int
    """
    try:
        from azure.storage.blob import BlobServiceClient
    except ImportError:
        raise ImportError(
            "azure-storage-blob required. "
            "Install with: pip install azure-storage-blob"
        )

    account_name = account_name or os.environ.get("AZURE_STORAGE_ACCOUNT")
    if not account_name:
        raise ValueError(
            "Storage account name required. Provide account_name or "
            "set AZURE_STORAGE_ACCOUNT environment variable"
        )

    if credential is None:
        credential = get_azure_credentials()

    account_url = f"https://{account_name}.blob.core.windows.net"
    blob_service = BlobServiceClient(account_url=account_url, credential=credential)
    container_client = blob_service.get_container_client(container_name)

    local_path = Path(local_path)
    downloaded = []
    total_size = 0

    # List blobs matching prefix
    blobs = list(container_client.list_blobs(name_starts_with=blob_name))

    if len(blobs) == 1 and blobs[0].name == blob_name:
        # Single blob download
        local_path.parent.mkdir(parents=True, exist_ok=True)
        blob_client = container_client.get_blob_client(blob_name)
        with open(local_path, "wb") as f:
            stream = blob_client.download_blob()
            f.write(stream.readall())
        size = blobs[0].size
        total_size += size
        downloaded.append({"local_path": str(local_path), "size_bytes": size})
    else:
        # Multiple blobs (prefix download)
        for blob in blobs:
            relative = blob.name[len(blob_name):].lstrip("/")
            target = local_path / relative if relative else local_path / blob.name.split("/")[-1]
            target.parent.mkdir(parents=True, exist_ok=True)
            blob_client = container_client.get_blob_client(blob.name)
            with open(target, "wb") as f:
                stream = blob_client.download_blob()
                f.write(stream.readall())
            total_size += blob.size
            downloaded.append({"local_path": str(target), "size_bytes": blob.size})

    return {
        "downloaded": downloaded,
        "total_size_bytes": total_size,
        "container": container_name,
        "account": account_name,
    }


# --- Azure ML Jobs ---

def create_azure_ml_job(script_path, compute_target, experiment_name,
                        workspace_config=None, environment_name=None,
                        data_inputs=None, sweep_config=None):
    """Create and submit an Azure ML training job.

    Args:
        script_path: path to training script
        compute_target: name of compute target in workspace
        experiment_name: experiment name for tracking
        workspace_config: dict with subscription_id, resource_group, workspace_name
                         (default: read from .azureml/config.json)
        environment_name: Azure ML environment name (default: auto-detect)
        data_inputs: dict of input name -> data asset URI
        sweep_config: dict with search_space, sampling, metric, goal
                     (if provided, creates a sweep job instead)

    Returns:
        dict with 'job_name', 'status', 'url', 'experiment'
    """
    try:
        from azure.ai.ml import MLClient, command, Input
        from azure.ai.ml.sweep import Choice, Uniform, LogUniform, BanditPolicy
    except ImportError:
        raise ImportError(
            "azure-ai-ml required. "
            "Install with: pip install azure-ai-ml"
        )

    credential = get_azure_credentials()

    # Connect to workspace
    if workspace_config:
        ml_client = MLClient(
            credential=credential,
            subscription_id=workspace_config["subscription_id"],
            resource_group_name=workspace_config["resource_group"],
            workspace_name=workspace_config["workspace_name"],
        )
    else:
        # Try to read from .azureml/config.json
        config_path = Path(".azureml/config.json")
        if config_path.exists():
            config = json.loads(config_path.read_text())
            ml_client = MLClient(
                credential=credential,
                subscription_id=config["subscription_id"],
                resource_group_name=config["resource_group"],
                workspace_name=config["workspace_name"],
            )
        else:
            raise FileNotFoundError(
                "No workspace config found. Provide workspace_config dict "
                "or create .azureml/config.json"
            )

    # Build inputs
    inputs = {}
    if data_inputs:
        for name, uri in data_inputs.items():
            inputs[name] = Input(type="uri_folder", path=uri)

    # Create command job
    job = command(
        code=str(Path(script_path).parent),
        command=f"python {Path(script_path).name}",
        inputs=inputs,
        environment=environment_name or "AzureML-sklearn-1.0-ubuntu20.04-py38-cpu:1",
        compute=compute_target,
        experiment_name=experiment_name,
        display_name=f"{experiment_name}-run",
    )

    if sweep_config:
        # Convert to sweep job
        from azure.ai.ml.sweep import BanditPolicy

        sweep_job = job.sweep(
            sampling_algorithm=sweep_config.get("sampling", "bayesian"),
            primary_metric=sweep_config.get("metric", "accuracy"),
            goal=sweep_config.get("goal", "maximize"),
        )
        sweep_job.set_limits(
            max_total_trials=sweep_config.get("max_trials", 20),
            max_concurrent_trials=sweep_config.get("max_concurrent", 4),
            timeout=sweep_config.get("timeout_minutes", 120),
        )
        sweep_job.early_termination = BanditPolicy(
            slack_factor=0.1, evaluation_interval=2
        )
        returned_job = ml_client.jobs.create_or_update(sweep_job)
    else:
        returned_job = ml_client.jobs.create_or_update(job)

    studio_url = (
        f"https://ml.azure.com/runs/{returned_job.name}"
        f"?wsid=/subscriptions/{ml_client.subscription_id}"
        f"/resourcegroups/{ml_client.resource_group_name}"
        f"/workspaces/{ml_client.workspace_name}"
    )

    return {
        "job_name": returned_job.name,
        "status": returned_job.status,
        "url": studio_url,
        "experiment": experiment_name,
        "compute": compute_target,
    }


# --- Azure ML Deployment ---

def deploy_azure_endpoint(model_name, model_version, endpoint_name=None,
                          instance_type="Standard_DS3_v2", instance_count=1,
                          workspace_config=None):
    """Deploy a registered model to an Azure ML managed online endpoint.

    Args:
        model_name: registered model name in Azure ML
        model_version: model version number
        endpoint_name: endpoint name (default: {model_name}-endpoint)
        instance_type: compute SKU (default: Standard_DS3_v2)
        instance_count: number of instances (default: 1)
        workspace_config: dict with subscription_id, resource_group, workspace_name

    Returns:
        dict with 'endpoint_name', 'endpoint_url', 'deployment_name',
        'instance_type', 'instance_count', 'status'
    """
    try:
        from azure.ai.ml import MLClient
        from azure.ai.ml.entities import (
            ManagedOnlineEndpoint,
            ManagedOnlineDeployment,
            Model,
        )
    except ImportError:
        raise ImportError(
            "azure-ai-ml required. "
            "Install with: pip install azure-ai-ml"
        )

    credential = get_azure_credentials()

    # Connect to workspace
    if workspace_config:
        ml_client = MLClient(
            credential=credential,
            subscription_id=workspace_config["subscription_id"],
            resource_group_name=workspace_config["resource_group"],
            workspace_name=workspace_config["workspace_name"],
        )
    else:
        config_path = Path(".azureml/config.json")
        if config_path.exists():
            config = json.loads(config_path.read_text())
            ml_client = MLClient(
                credential=credential,
                subscription_id=config["subscription_id"],
                resource_group_name=config["resource_group"],
                workspace_name=config["workspace_name"],
            )
        else:
            raise FileNotFoundError(
                "No workspace config found. Provide workspace_config dict "
                "or create .azureml/config.json"
            )

    endpoint_name = endpoint_name or f"{model_name}-endpoint"
    deployment_name = f"{model_name}-deploy-1"

    # Create endpoint
    endpoint = ManagedOnlineEndpoint(
        name=endpoint_name,
        description=f"Endpoint for {model_name}",
        auth_mode="key",
    )

    try:
        ml_client.online_endpoints.begin_create_or_update(endpoint).result()
    except Exception as e:
        if "already exists" not in str(e).lower():
            raise

    # Get model reference
    model = ml_client.models.get(name=model_name, version=str(model_version))

    # Create deployment
    deployment = ManagedOnlineDeployment(
        name=deployment_name,
        endpoint_name=endpoint_name,
        model=model.id,
        instance_type=instance_type,
        instance_count=instance_count,
    )

    ml_client.online_deployments.begin_create_or_update(deployment).result()

    # Set traffic to 100%
    endpoint.traffic = {deployment_name: 100}
    ml_client.online_endpoints.begin_create_or_update(endpoint).result()

    # Get endpoint details
    endpoint_details = ml_client.online_endpoints.get(endpoint_name)

    return {
        "endpoint_name": endpoint_name,
        "endpoint_url": endpoint_details.scoring_uri,
        "deployment_name": deployment_name,
        "instance_type": instance_type,
        "instance_count": instance_count,
        "status": endpoint_details.provisioning_state,
    }


# --- Azure Synapse ---

def run_synapse_query(query, endpoint=None, pool_name=None, credential=None):
    """Execute a SQL query against Azure Synapse Analytics.

    Args:
        query: SQL query string
        endpoint: Synapse workspace endpoint (or set SYNAPSE_ENDPOINT)
        pool_name: SQL pool name (default: 'Built-in' serverless pool)
        credential: Azure credential object (default: DefaultAzureCredential)

    Returns:
        dict with 'columns': list, 'rows': list of lists,
        'row_count': int, 'execution_time_ms': float
    """
    import time

    endpoint = endpoint or os.environ.get("SYNAPSE_ENDPOINT")
    if not endpoint:
        raise ValueError(
            "Synapse endpoint required. Provide endpoint or "
            "set SYNAPSE_ENDPOINT environment variable"
        )

    if credential is None:
        credential = get_azure_credentials()

    pool_name = pool_name or "Built-in"

    # Use pyodbc for Synapse SQL
    try:
        import pyodbc
    except ImportError:
        raise ImportError(
            "pyodbc required for Synapse SQL queries. "
            "Install with: pip install pyodbc"
        )

    # Build connection string
    server = endpoint.replace("https://", "").replace(".sql.azuresynapse.net", "")
    conn_str = (
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={server}.sql.azuresynapse.net;"
        f"DATABASE={pool_name};"
        f"Authentication=ActiveDirectoryInteractive;"
        f"Encrypt=yes;TrustServerCertificate=no;"
    )

    start_time = time.time()
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()
    cursor.execute(query)

    columns = [desc[0] for desc in cursor.description] if cursor.description else []
    rows = cursor.fetchall() if columns else []
    execution_time_ms = (time.time() - start_time) * 1000

    cursor.close()
    conn.close()

    return {
        "columns": columns,
        "rows": [list(row) for row in rows],
        "row_count": len(rows),
        "execution_time_ms": round(execution_time_ms, 2),
        "pool": pool_name,
        "endpoint": endpoint,
    }


# --- Utility Functions ---

def _get_ml_client(workspace_config=None):
    """Get an MLClient instance from config or environment.

    Internal helper used by multiple functions.

    Args:
        workspace_config: dict with subscription_id, resource_group, workspace_name

    Returns:
        azure.ai.ml.MLClient instance
    """
    try:
        from azure.ai.ml import MLClient
    except ImportError:
        raise ImportError(
            "azure-ai-ml required. "
            "Install with: pip install azure-ai-ml"
        )

    credential = get_azure_credentials()

    if workspace_config:
        return MLClient(
            credential=credential,
            subscription_id=workspace_config["subscription_id"],
            resource_group_name=workspace_config["resource_group"],
            workspace_name=workspace_config["workspace_name"],
        )

    config_path = Path(".azureml/config.json")
    if config_path.exists():
        config = json.loads(config_path.read_text())
        return MLClient(
            credential=credential,
            subscription_id=config["subscription_id"],
            resource_group_name=config["resource_group"],
            workspace_name=config["workspace_name"],
        )

    # Try environment variables
    sub_id = os.environ.get("AZURE_SUBSCRIPTION_ID")
    rg = os.environ.get("AZURE_RESOURCE_GROUP")
    ws = os.environ.get("AZURE_ML_WORKSPACE")
    if all([sub_id, rg, ws]):
        return MLClient(
            credential=credential,
            subscription_id=sub_id,
            resource_group_name=rg,
            workspace_name=ws,
        )

    raise FileNotFoundError(
        "No workspace config found. Provide workspace_config dict, "
        "create .azureml/config.json, or set AZURE_SUBSCRIPTION_ID, "
        "AZURE_RESOURCE_GROUP, AZURE_ML_WORKSPACE environment variables"
    )


def list_compute_targets(workspace_config=None):
    """List all compute targets in the Azure ML workspace.

    Args:
        workspace_config: dict with subscription_id, resource_group, workspace_name

    Returns:
        list of dicts with 'name', 'type', 'sku', 'state', 'min_nodes', 'max_nodes'
    """
    ml_client = _get_ml_client(workspace_config)
    computes = ml_client.compute.list()

    targets = []
    for c in computes:
        info = {
            "name": c.name,
            "type": c.type,
            "state": getattr(c, "provisioning_state", "unknown"),
        }
        if hasattr(c, "size"):
            info["sku"] = c.size
        if hasattr(c, "scale_settings"):
            info["min_nodes"] = getattr(c.scale_settings, "min_instances", None)
            info["max_nodes"] = getattr(c.scale_settings, "max_instances", None)
        targets.append(info)

    return targets


def list_registered_models(workspace_config=None, top=20):
    """List registered models in Azure ML model registry.

    Args:
        workspace_config: dict with subscription_id, resource_group, workspace_name
        top: maximum number of models to return

    Returns:
        list of dicts with 'name', 'version', 'description', 'tags', 'created'
    """
    ml_client = _get_ml_client(workspace_config)
    models = ml_client.models.list()

    result = []
    for i, model in enumerate(models):
        if i >= top:
            break
        result.append({
            "name": model.name,
            "version": model.version,
            "description": model.description or "",
            "tags": dict(model.tags) if model.tags else {},
            "created": str(model.creation_context.created_at) if model.creation_context else None,
        })

    return result
