# Bronze and silver layers on Azure Databricks

Lab: https://datavidhya.com/labs/databricks-medallion-bronze-silver/ (Medium, Azure). Done on 2026-12-16.

**Outcome:** 8 of 8 stages, nothing blocked. The code ran through the Databricks API instead of the
notebook page (see below).

## What it builds
| Layer | Table | Holds |
|---|---|---|
| Landing | volume `bronze.landing` | The JSON files as they arrived |
| Bronze | `bronze.orders` | Every event as text, plus source file and load time |
| Silver | `silver.orders` | One typed, tidy row per order: its latest event |
| Silver | `silver.orders_quarantine` | Rows with no valid order ID, amount or time |

## Results
| After | Bronze | Silver | Quarantine |
|---|---|---|---|
| Day one | 9 | 5 | 2 |
| Day two | 13 (9 + 4) | 8 | 2 |

- Quarantined: order 5004 (amount `N/A`) and customer C105's order, which has no ID.
- Order 5003 moved from PLACED to DELIVERED; still one row.
- Silver amounts total 15,388.00, equal to a separate calculation from the local JSON files.
- `coupon_code` arrived on day two. The first load failed with `UNKNOWN_FIELD_EXCEPTION`, as the lab
  intends, and the retry loaded only the 4 new rows.
- Bronze history: version 0 created the table, 1 loaded 9 rows, 2 was the schema change (no rows),
  3 loaded 4 rows.
- Lineage: `silver.orders` is built from `bronze.orders`.

## Difference from the lab
The Databricks console says it does not support automated browser control. So the compute was created and
the cells were run one by one with the official Databricks command-line tool (1.30.0) and API. The
notebook was imported into the workspace, but its page shows no outputs, and lineage was read from the API
instead of the Lineage tab.

Compute: one `Standard_D4ds_v4`, Personal Compute policy, runtime 19 (Spark 4.2), no ML. It took about
5 to 7 minutes to start and was terminated at the end.

## Files
- `medallion_bronze_silver.py`: all the cells, with expected counts in comments.
- `input datasets/`: the original files (1,736 and 863 bytes, the same sizes as in the volume).

## Re-run
1. In Databricks, use Workspace > Import on the `.py` file. It opens as a notebook.
2. Attach compute and run the cells in order. Cell 7 is meant to fail once; carry on with cell 8.
3. To start again from nothing, drop the `bronze` and `silver` schemas with `CASCADE`. The volume also
   holds Auto Loader's memory of loaded files, so clearing only the tables would leave bronze empty.
4. Terminate the compute.
