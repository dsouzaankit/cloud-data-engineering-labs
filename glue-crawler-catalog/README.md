# Glue crawler and Data Catalog

Lab: https://datavidhya.com/labs/glue-crawler-catalog/ (Medium, AWS). Done on 2026-12-16.

**Outcome:** 7 of 7 stages, with a real crawler.

The first session ended at 5 of 7: AWS refused to create the crawler
(`Failed to submit crawler: Account ... is denied access`), so Athena made the tables. A second session, on
another AWS account, accepted the crawler. Both gave the same results.

## What happened
- **Crawler:** ran in 34 s and created two tables, `products` (CSV) and `events` (JSON).
- **The wrong guess:** it typed `products.product_code` as `bigint`, because every code is made of digits.
- **Before the fix:** `00042` read as 42, and the join failed with
  `TYPE_MISMATCH: Cannot apply operator: varchar = bigint`.
- **The fix:** in the Glue console, the column was changed to `string`, saved as table version 1.
- **After the fix:** the zeros came back and all 8 events matched a product. The S3 files did not change.

## Results
| Product | Events | Purchases |
|---|---|---|
| Hex Bolt M6 | 2 | 0 |
| Rubber Gasket | 2 | 1 |
| Sprocket 12T | 2 | 1 |
| Ball Bearing 608 | 1 | 0 |
| Hose Clamp | 1 | 0 |

The same counts come from the local files.

## Crawler settings
Name `products-events-crawler`, source `s3://<bucket>/data/` (crawl all sub-folders), role
`GlueCrawlerLabRole-*`, database `catalog_db_*`, no table prefix, on demand. Pointing it at `data/` is what
gives one table per sub-folder.

## Files
- `athena_queries.sql`: the queries, plus table definitions for when the crawler is blocked
- `input datasets/products.csv` (352 bytes) and `input datasets/events.json` (958 bytes): identical to the
  first session's originals (MD5 hashes matched)

## Re-run
1. Create the crawler with the settings above and run it.
2. In Athena, choose the `crawler-catalog-*` workgroup and run queries 4 and 5 to see the problem.
3. Glue > Tables > products > Edit schema: set `product_code` to string and save as a new table version.
4. Run queries 4, 5, 7 and 8.

If creating the crawler is refused, try a new session, or use statements 2 and 3 instead.

## Worth remembering
Codes with leading zeros are labels, not numbers. Check a crawler's types before anyone uses the table.
