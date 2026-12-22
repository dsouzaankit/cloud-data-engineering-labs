# Delta Lake MERGE, time travel and RESTORE on Azure Databricks

Lab: https://datavidhya.com/labs/databricks-delta-time-travel-merge/ (Medium, Azure). Done on 2026-12-16.

**Outcome:** 9 of 9 stages, nothing blocked. The code ran through the Databricks API instead of the
notebook page (see below).

## Results
| Step | Result |
|---|---|
| Starting snapshot | 6 orders |
| Day one MERGE | 5 affected: 2 updated, 1 deleted, 2 inserted. 7 orders |
| Day two MERGE | Refused: order 1004 appears twice (`DELTA_MULTIPLE_SOURCE_ROW_MATCHING_TARGET_ROW_IN_MERGE`) |
| Day two, latest change per order only | 2 affected: 1 updated, 1 inserted. 8 orders |
| UPDATE without WHERE (deliberate) | All 8 orders CANCELLED |
| RESTORE to version 3 | 2 DELIVERED, 4 PLACED, 2 SHIPPED again |
| Correct UPDATE | Only order 1006 CANCELLED |
| VACUUM, 0 hours | Refused (`DELTA_VACUUM_RETENTION_PERIOD_TOO_SHORT`) |
| VACUUM, 168 hours, dry run | Nothing to delete |

The final table (8 orders, 14,536.00 in total) is identical to one calculated separately from the CSV files.

## Version history
| Version | Operation |
|---|---|
| 0 | Table created |
| 1 | MERGE, day one |
| 2 | OPTIMIZE, run automatically by Unity Catalog |
| 3 | MERGE, day two: the last good version |
| 4 | UPDATE with predicate `[]`: the mistake |
| 5 | RESTORE to version 3 |
| 6 | UPDATE of order 1006 |

Automatic OPTIMIZE runs shift the numbers, so the notebook finds the good version from the history instead
of assuming 3.

## Difference from the lab
The Databricks console says it does not support automated browser control. So the compute was created and
the cells were run one by one with the official Databricks command-line tool and API. The notebook was
imported into the workspace, but its page shows no outputs.

Compute: one `Standard_D4ds_v4`, Personal Compute policy, runtime 19, no ML. Terminated at the end.

## Files
- `delta_time_travel_merge.py`: all the cells, with expected results in comments.
- `input datasets/`: the original files, the same sizes as in the Databricks volume (404, 391, 252 bytes).

## Re-run
1. In Databricks, use Workspace > Import on the `.py` file. It opens as a notebook.
2. Attach compute and run the cells in order. Cells 6 and 13 are meant to fail; carry on with the next one.
3. To start again, run `DROP SCHEMA sales CASCADE` first. Without it the old history stays, and cell 10
   would pick the version before the first mistake in that old history.
4. Terminate the compute.

## Worth remembering
- A MERGE source needs one row per key. Keep the latest change before merging, even when data looks clean.
- `s.updated_at > t.updated_at` stops late changes from overwriting newer ones.
- Time travel only reaches back as far as files survive VACUUM: 7 days by default.
