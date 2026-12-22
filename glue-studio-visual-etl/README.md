# Build a visual ETL job in Glue Studio

Lab: https://datavidhya.com/labs/glue-studio-visual-etl/ (Medium, AWS). Done on 2026-12-16.

**Outcome:** 7 of 7 stages, nothing blocked or substituted. Glue accepted the job on this session's AWS
account, unlike the accounts in the two earlier Glue labs.

## How it works
The job has four boxes: catalog table `customers_raw`, Filter, Change Schema, Amazon S3. It keeps
customers worth more than 100 who signed up in January 2024, turns `signup_ts` from text into a
timestamp, renames `full_name` to `customer_name`, then writes Parquet and the table `customers_curated`.

## Results
| Country | Customers | Total lifetime value |
|---|---|---|
| CN | 1 | 5,820.75 |
| IE | 1 | 2,210.00 |
| IN | 1 | 1,240.50 |
| MX | 1 | 640.40 |
| BR | 1 | 310.00 |

- 5 of the 12 source rows are kept, worth 10,221.65. The same numbers come from the local input file.
- Athena reports `signup_ts` as `timestamp(3)` in the new table.
- The job ran once and succeeded in 1 min 39 s.

## Differences from the lab
- The job is named `customers-curate-visual-omp5hb`, because another learner's job already had the lab's name.
- It used 2 workers instead of the default 10, as the file is tiny.

## Files
- `customers_curate_visual.py`: the script Glue generated, with shorter node names and placeholders. This
  tidied copy was only checked for syntax; the original ran.
- `athena_queries.sql`: check queries. The runs used full table names, and the January 2024 count was worked
  out locally instead of in Athena.
- `input datasets/customers.csv`: rebuilt from the table. Its size matches the original (651 bytes).

## Re-run
1. Glue Studio > Visual ETL. Name the job and add the source `customers_raw`.
2. Job details: choose the `GlueStudioLabRole-` role, 2 workers, and under Advanced properties point the
   script, Spark logs and temporary paths at the lab bucket. Save.
3. Add Filter: `lifetime_value > 100` AND `signup_ts` matches `2024-01.*`.
4. Add Change Schema: `signup_ts` to timestamp, `full_name` to `customer_name`.
5. Add the S3 target: Parquet, Snappy, `processed/`, create table `customers_curated`.
6. Save, run, wait for Succeeded, then query in the `studio-visual-etl-` workgroup.

## Worth remembering
- A new node attaches to the selected one, so select the parent first.
- Save does nothing, with no message, while a node still has an error.
- The visual Filter can't use boolean columns, and text columns only offer a regex match.
- A preview keeps a session running. End it when finished.
- Running the job again adds more files, so rows would be duplicated.
