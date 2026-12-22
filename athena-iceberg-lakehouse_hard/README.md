# Iceberg lakehouse with Athena

Lab: https://datavidhya.com/labs/athena-iceberg-lakehouse/ (Hard, run on 2026-12-16, region ap-south-1)

## Outcome

All 8 stages done in the sandbox and checked. Nothing was blocked or substituted.

| Stage | Result |
|---|---|
| 1. Sign in | Done |
| 2. Explore data, pick workgroup | 10 orders; engine v3 workgroup selected |
| 3. Source table over CSV | `orders_raw`, 10 rows |
| 4. Iceberg table | `orders_iceberg`, 10 rows, `order_date` cast to a date |
| 5. UPDATE and DELETE | 8 rows left, all SHIPPED |
| 6. Time travel | First snapshot still returns the original 10 rows |
| 7. Metadata | History, files and manifests read; 13 files in the S3 metadata folder |
| 8. Challenge INSERT | Count goes from 8 to 10 |

## Snapshots

| Write | Operation | Rows after | Snapshot ID |
|---|---|---|---|
| CREATE TABLE AS | append | 10 (5 PLACED, 3 SHIPPED, 2 CANCELLED) | 4416237964052184160 |
| UPDATE | overwrite | 10 (expected; not queried) | 8048443158953658560 |
| DELETE | overwrite | 8 (all SHIPPED) | 4718446950215189249 |
| INSERT | append | 10 | 1010058906399601705 |

## What to remember

- Every write adds a snapshot and keeps the old ones, which is why older versions stay readable.
- After the DELETE, `$files` still listed the original 10-row Parquet file beside a 5-row file from
  the UPDATE, so adding up its `record_count` does not give the live row count. Use `count(*)`.
- OPTIMIZE and VACUUM are described in the lab as production upkeep. They were not run here.

## Files

- `iceberg_queries.sql`: the lab's statements, tidied after the run. A few were run with small
  differences, such as casting IDs to text or comparing counts in one query.
- `input datasets/orders.csv`: the original input file, downloaded from the lab bucket.

## To run again

Start a new session, then change the bucket name in the SQL. Select the `iceberg-lakehouse-*` workgroup
and the `lakehouse_db_*` database, and run the statements one at a time. Replace the snapshot IDs and the
timestamp with values from the new snapshot list.
