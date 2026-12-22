# Glue ETL: raw CSV to curated Parquet

Lab: https://datavidhya.com/labs/glue-etl-pyspark/ (Medium, AWS, region ap-south-1). Done on 2026-12-16.

**Outcome:** 6 of 6 stages, with the real Glue job.

The first two sessions ended at 4 of 6: AWS refused to create the job on both accounts
(`createJob: AccessDeniedException: Account ... is denied access`), and an Athena INSERT stood in for it.
A third session got another account, where the same script ran first time. Both methods gave the same totals.

## What the job does
Keeps `completed` orders, casts `quantity` to int and `unit_price` to double, and adds
`total_amount = round(quantity * unit_price, 2)`. Of 20 raw orders, 15 are completed, 3 pending and
2 cancelled.

## Results
| Category | Revenue |
|---|---|
| Electronics | 2298.87 |
| Furniture | 1451.49 |
| **Total** | **3750.36** |

| Shipping country | Revenue |
|---|---|
| US | 1389.97 |
| UK | 947.93 |
| IN | 623.49 |
| BR | 449.00 |
| DE | 339.97 |
| **Total** | **3750.36** |

- The job succeeded in 1 min 34 s and wrote one 4.6 KB Parquet file.
- That is larger than the CSV (about 2 KB): Parquet adds fixed overhead, so it only saves space on bigger data.

## Settings
Script editor, Spark, Glue 6.0, Python 3, role `GlueEtlLabRole-*`, G 1X, 2 workers, 0 retries. The script,
Spark logs and temporary paths point at the lab bucket, so Glue doesn't need its own extra bucket.

## Files
- `sales_curate_job.py`: the script that ran. Set `BUCKET` for a new session.
- `athena_queries.sql`: table, checks and revenue queries. Statement 2 is the Athena workaround; skip it
  when the Glue job works.
- `input datasets/sales_transactions.csv`: rebuilt from the raw table. Every row matches the session's data.

## Re-run
1. Put the new bucket name in both files.
2. Create the job `sales-curate-job` with the settings above, save it and run it.
3. Wait for Succeeded, set an Athena results folder in the lab bucket, then run statements 1, 3, 4 and 5.

If saving the job fails with "Account ... is denied access", only a new session on another account helps.
