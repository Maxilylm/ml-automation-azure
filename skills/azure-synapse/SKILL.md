---
name: azure-synapse
description: "Generate and execute Synapse Analytics SQL queries and Spark jobs. Includes query optimization, result profiling, and table creation."
aliases: [synapse query, synapse sql, synapse spark, azure analytics]
extends: ml-automation
user_invocable: true
---

# Azure Synapse

Generate and execute queries against Azure Synapse Analytics. Supports serverless and dedicated SQL pools for T-SQL queries, and Spark pools for PySpark jobs. Includes query validation, execution monitoring, result profiling, optimization suggestions, and output export to local files or Synapse tables.

## When to Use

- You need to run SQL queries against a Synapse serverless or dedicated pool for feature engineering or data exploration.
- You want to submit a PySpark job to a Synapse Spark pool for large-scale data transformations.
- You need to profile query results (row counts, distributions, null rates) before feeding data into training.
- You want query optimization suggestions or cost estimates before executing expensive queries.

## Workflow

1. **Env Check** -- Verify Synapse endpoint, pool configuration, and credentials. Confirm pyodbc or Spark client availability.
2. **Input Analysis** -- Detect whether the input is a SQL query string, a `.sql` file, or a PySpark script. Validate syntax and estimate query cost.
3. **Query/Job Execution** -- Execute the query or submit the Spark job to the specified pool. Stream progress and handle timeouts.
4. **Result Profiling** -- Profile the output: column types, row count, null rates, value distributions, and execution time. Export results if requested.

## Report Bus Integration

Agents write structured JSON reports via `save_agent_report()`:

- **azure-data-engineer** -- query executed, pool name, row count, execution time, column profiles, export path.

## Full Specification

Usage: `/azure-synapse <query_or_script> [--pool <pool>] [--mode sql|spark]`

See `commands/azure-synapse.md` for the complete workflow.
