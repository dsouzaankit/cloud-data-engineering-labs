-- Run in Athena on 2026-12-16, one statement at a time, in database catalog_db_hmaz3h.
-- Replace the bucket name with your session's bucket.
-- Skip steps 1 to 3 when the Glue crawler works: it creates both tables itself.
-- They are the fallback from the first session, where AWS refused to create it.

-- 1. Helper: read both source files line by line (used to export them)
CREATE EXTERNAL TABLE raw_lines (line string)
LOCATION 's3://glue-crawler-catalog-bucket-fg7qwe/data/';

SELECT regexp_extract("$path", '[^/]+$') AS file, line, length(line) AS len
FROM raw_lines
ORDER BY file, "$file_modified_time";

-- 2. products: bigint is wrong on purpose, to copy the crawler's guess
CREATE EXTERNAL TABLE products (
  product_code bigint,
  name string,
  category string,
  price double,
  in_stock boolean
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
LOCATION 's3://glue-crawler-catalog-bucket-fg7qwe/data/products/'
TBLPROPERTIES ('classification'='csv', 'skip.header.line.count'='1');

-- 3. events
CREATE EXTERNAL TABLE events (
  event_id string,
  user_id int,
  event_type string,
  product_code string,
  ts string
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://glue-crawler-catalog-bucket-fg7qwe/data/events/'
TBLPROPERTIES ('classification'='json');

-- 4. Before the fix: zeros are lost. After it: 00042, 00108, ...
SELECT product_code, name, category FROM products LIMIT 10;

-- 5. Before the fix: TYPE_MISMATCH, varchar = bigint. After it: 8 rows
SELECT e.event_id, e.event_type, p.name
FROM events e
JOIN products p ON e.product_code = p.product_code
LIMIT 10;

-- 6. The fix is made in the Glue console, not in SQL:
--    Tables > products > Edit schema > product_code > string > Save as new table version.
--    Then run 4 and 5 again.

-- 7. Events per product
SELECT p.name, p.category, count(*) AS events
FROM events e
JOIN products p ON e.product_code = p.product_code
GROUP BY p.name, p.category
ORDER BY events DESC, p.name;

-- 8. Challenge: purchases per product
SELECT p.name, p.category, count(*) AS purchases
FROM events e
JOIN products p ON e.product_code = p.product_code
WHERE e.event_type = 'purchase'
GROUP BY p.name, p.category
ORDER BY purchases DESC, p.name;
