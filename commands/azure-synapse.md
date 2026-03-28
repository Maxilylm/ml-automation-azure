# /azure-synapse

Generate and execute Synapse Analytics SQL or Spark jobs.

## Usage

```
/azure-synapse <query_or_script> [--pool <pool_name>] [--mode sql|spark] [--output <path>] [--save-table <table_name>]
```

- `query_or_script`: SQL query string, SQL file path, or PySpark script path
- `--pool`: Synapse pool name (SQL or Spark)
- `--mode`: execution mode (default: auto-detect)
- `--output`: save results to local file (CSV, Parquet)
- `--save-table`: save results as a Synapse table

## Workflow

### Stage 0: Environment Check

1. Check if `ml_utils.py` exists in `src/` — if missing, copy from core plugin (`~/.claude/plugins/*/templates/ml_utils.py`)
2. Check if `azure_utils.py` exists in `src/` — if missing, copy from this plugin's `templates/azure_utils.py`
3. Verify Azure credentials
4. Verify Synapse workspace connectivity
5. List available pools (SQL and Spark)

### Stage 1: Input Analysis

1. Detect input type:
   - Inline SQL query string
   - `.sql` file path
   - `.py` PySpark script path
2. If SQL:
   - Parse and validate SQL syntax
   - Detect query type (SELECT, CREATE, INSERT, DDL)
   - Estimate query complexity (joins, aggregations, window functions)
3. If PySpark:
   - Analyze script for required libraries
   - Detect data sources and sinks
4. Report: input type, mode, estimated complexity

### Stage 2: Pool Selection

1. If `--pool` specified: verify pool exists and is active
2. If not specified:
   - For SQL: use serverless pool (default) or recommend dedicated pool for large queries
   - For Spark: list available Spark pools, select based on script requirements
3. Check pool status (running, paused, auto-pause)
4. Resume pool if paused (for dedicated pools)
5. Report: pool name, type, status, node configuration

### Stage 3: Query Execution (SQL mode)

1. Connect to Synapse SQL endpoint
2. Execute query:
   - For SELECT: fetch results with pagination (max 100K rows default)
   - For DDL/DML: execute and report affected rows
   - For stored procedures: execute with parameters
3. Handle errors:
   - Syntax errors: suggest corrections
   - Timeout: suggest query optimization
   - Permission errors: report required roles
4. If `--output`: save results to local file (CSV or Parquet)
5. If `--save-table`: create table from results

### Stage 4: Job Execution (Spark mode)

1. Upload PySpark script to Synapse workspace
2. Configure Spark batch job:
   - Pool name and node size
   - Driver and executor memory
   - Required library packages
3. Submit Spark batch job
4. Monitor job progress and logs
5. Retrieve output data if applicable

### Stage 5: Results and Optimization

1. Profile query/job results:
   - Row count, column count, data types
   - Execution time and resource usage
   - Query plan analysis (for SQL)
2. Suggest optimizations:
   - Index recommendations
   - Partition pruning opportunities
   - Query rewrite suggestions
   - Distribution key recommendations
3. If `--save-table`: verify table creation

### Stage 6: Report

```python
from ml_utils import save_agent_report
save_agent_report("azure-data-engineer", {
    "status": "completed",
    "mode": mode,
    "pool": pool_name,
    "query_type": query_type,
    "execution_time_seconds": execution_time,
    "rows_returned": row_count,
    "output_file": output_path,
    "saved_table": table_name,
    "optimization_suggestions": suggestions,
    "recommendations": recommendations
})
```

Print: execution mode, pool, row count, execution time, output location, optimization suggestions.
