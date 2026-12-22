# Build a Fabric lakehouse with a OneLake shortcut and a dataflow

Lab: https://datavidhya.com/labs/fabric-lakehouse-onelake-shortcut/ (Medium, Azure/Fabric). Done on 2026-12-16.

**Outcome:** 11 of 11 stages, nothing blocked or substituted.

## How it works
Two CSV files sit in a Data Lake account. The lakehouse reaches them through a shortcut named `erp`, so
the raw files are not copied. `products.csv` is loaded straight into a table. `sales_2026_09.csv` is
cleaned by the dataflow `df_clean_sales`, which writes the table `sales_clean`. SQL joins the two.

## Results
| Store | Orders | Revenue | Gross margin |
|---|---|---|---|
| Bengaluru | 1 | 6,999 | 2,799 |
| Pune | 3 | 5,598 | 2,248 |
| Mumbai | 4 | 4,594 | 1,984 |
| Chennai | 2 | 3,099 | 1,299 |
| Delhi | 2 | 2,243 | 1,063 |

- These equal the totals worked out from the local input files (12 orders, revenue 22,533).
- `products` has 8 rows and `sales_clean` has 12. The dataflow run succeeded in 31 seconds.
- Cleaning removes the blank line, the test store and the refund.

## Files
- `clean_sales.pq`: the dataflow script that ran, with the two session ids replaced by placeholders.
- `store_margin.sql`: the final query. The run used the same text on one line.
- `input datasets/`: copies of both input files.

## Re-run
1. Create a lakehouse with schemas in a workspace that has Fabric capacity.
2. Under Files, add a shortcut to the Data Lake container and name it `erp`.
3. Load `products.csv` to a new table `dbo.products`.
4. Create a Dataflow Gen2, pick Files > erp > sales, and add the steps from `clean_sales.pq`.
5. Set the destination to a new table `sales_clean` in `dbo`, with automatic settings. Save and run.
6. Open the SQL analytics endpoint and run `store_margin.sql`.

## Worth remembering
- A shortcut is a pointer; loading to a table makes a real Delta copy.
- The SQL analytics endpoint only reads lakehouse tables. Changes go through Spark or a dataflow.
- The Recent runs list does not refresh itself; use its refresh icon.
