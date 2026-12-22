# Incremental loads from Azure SQL with Data Factory watermarks

Lab: https://datavidhya.com/labs/adf-incremental-load-watermark/ (Medium, Azure). Done on 2026-12-16.

**Outcome:** 7 of 7 stages, nothing blocked or substituted.

## How it works
The database keeps a watermark: the newest `ModifiedDate` already copied. Each run reads the old
watermark and the newest date in the table, copies only the rows in between to the lake as Parquet,
then moves the watermark forward. The factory signs in with its managed identity, so no password is
stored.

## Results
| Run | Situation | Rows copied | File size | Watermark afterwards |
|---|---|---|---|---|
| 1 | First load, watermark 1900-01-01 | 32 | 7,908 bytes | 2008-06-08 |
| 2 | Nothing changed | 0 | 720 bytes (no rows) | Not checked separately |
| 3 | Order 71774 edited | 1 | 5,013 bytes | 2026-12-16 11:29:08.120 |

- The table held 32 orders, counted in SQL before run 1.
- After run 3 the watermark equalled the edited order's `ModifiedDate` to the millisecond.
- The lake folder `raw/orders` held three files, one per run.

## Files
- `watermark_setup.sql`: control table, procedure, factory user and grants, test update, checks
- `data factory/`: definitions of the pipeline and both datasets. The pipeline was pasted into the
  Studio code view instead of being drawn by hand; the result is the same four activities.
- `input datasets/SalesOrderHeader.csv`: the 32 orders before the edit, 22 columns. The source is a
  database table, so this is an export, not an original file. Its checksum matches the rows read in
  Data Factory. Empty cells were NULL or empty in the table; the export does not tell them apart.

## Re-run
1. Run `watermark_setup.sql` steps 1 to 4 with your factory name.
2. In Studio, create the linked services `ls_sql_retaildb` (Azure SQL) and `ls_datalake` (Data Lake
   Gen2), both with the system-assigned managed identity, and test them.
3. Create the two datasets and the pipeline, then paste each definition with the `{}` button.
4. Debug twice, run step 5 of the SQL, Debug again, then run step 6.

## Limits of the pattern
It cannot see deleted rows, and it misses rows whose `ModifiedDate` is not updated.
