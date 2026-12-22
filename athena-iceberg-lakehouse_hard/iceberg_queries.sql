-- Iceberg lakehouse lab. Run one statement at a time in Athena, using the iceberg-lakehouse-*
-- workgroup (engine v3) and the lakehouse_db_* database.
-- The bucket name, snapshot IDs and timestamp belong to the 2026-12-16 session; change them for a new one.

-- 1. Read-only staging table over the raw CSV
CREATE EXTERNAL TABLE IF NOT EXISTS orders_raw (
  order_id int, customer string, product string,
  status string, amount double, order_date string
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
LOCATION 's3://athena-iceberg-lakehouse-bucket-ijw6nf/raw/orders/'
TBLPROPERTIES ('skip.header.line.count' = '1');

SELECT status, count(*) AS orders, sum(amount) AS total FROM orders_raw GROUP BY status;

-- 2. Iceberg copy with a real date column (first snapshot)
CREATE TABLE orders_iceberg
WITH (
  table_type = 'ICEBERG',
  is_external = false,
  format = 'PARQUET',
  location = 's3://athena-iceberg-lakehouse-bucket-ijw6nf/iceberg/orders_iceberg'
) AS
SELECT order_id, customer, product, status, amount, CAST(order_date AS date) AS order_date
FROM orders_raw;

-- 3. Row-level changes: one new snapshot each. Run each once.
UPDATE orders_iceberg SET status = 'SHIPPED' WHERE status = 'PLACED';
DELETE FROM orders_iceberg WHERE status = 'CANCELLED';
SELECT status, count(*) AS orders FROM orders_iceberg GROUP BY status;

-- 4. Time travel: take an ID or time from the snapshot list
SELECT snapshot_id, committed_at, operation FROM "orders_iceberg$snapshots" ORDER BY committed_at;
SELECT status, count(*) AS orders FROM orders_iceberg FOR VERSION AS OF 4416237964052184160 GROUP BY status;
SELECT count(*) FROM orders_iceberg FOR TIMESTAMP AS OF TIMESTAMP '2026-12-16 05:33:50 UTC';

-- 5. Metadata tables
SELECT * FROM "orders_iceberg$history";
SELECT file_path, record_count, file_size_in_bytes FROM "orders_iceberg$files";
SELECT * FROM "orders_iceberg$manifests";

-- 6. Challenge: append two orders (run once), then compare before and after
INSERT INTO orders_iceberg VALUES
  (1011, 'Hana Kim', 'Sprocket 12T', 'PLACED', 41.25, DATE '2024-02-10'),
  (1012, 'Marco Bianchi', 'Ball Bearing 608', 'SHIPPED', 19.75, DATE '2024-02-10');
SELECT count(*) FROM orders_iceberg FOR VERSION AS OF 4718446950215189249;
SELECT count(*) FROM orders_iceberg FOR VERSION AS OF 1010058906399601705;
