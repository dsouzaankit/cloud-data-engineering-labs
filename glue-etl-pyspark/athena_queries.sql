-- Athena queries for the lab. Run one statement at a time with the sales_db_* database selected.
-- The bucket name belongs to one lab session; change it for a new session.

-- 1. Table over the curated Parquet
CREATE EXTERNAL TABLE IF NOT EXISTS curated_sales (
  order_id         string,
  customer_name    string,
  email            string,
  product          string,
  category         string,
  quantity         int,
  unit_price       double,
  order_date       string,
  shipping_country string,
  payment_method   string,
  status           string,
  total_amount     double
)
STORED AS PARQUET
LOCATION 's3://glue-etl-lab-bucket-4wl7zx/curated/sales_transactions/';

-- 2. WORKAROUND, only when the Glue job cannot be created: same transformation in SQL.
--    Run once. INSERT appends, so a second run duplicates rows.
--    Skip this if sales_curate_job.py has already written the Parquet.
INSERT INTO curated_sales
SELECT order_id, customer_name, email, product, category,
  CAST(quantity AS integer),
  CAST(unit_price AS double),
  order_date, shipping_country, payment_method, status,
  round(CAST(quantity AS integer) * CAST(unit_price AS double), 2)
FROM raw_sales_transactions
WHERE status = 'completed';

-- 3. Check: only completed orders (15 orders, 3750.36)
SELECT status, count(*) AS orders, round(sum(total_amount), 2) AS revenue
FROM curated_sales
GROUP BY status;

-- 4. Revenue per category
SELECT category, round(sum(total_amount), 2) AS revenue
FROM curated_sales
GROUP BY category
ORDER BY revenue DESC;

-- 5. Challenge: revenue per shipping country
SELECT shipping_country, round(sum(total_amount), 2) AS revenue
FROM curated_sales
GROUP BY shipping_country
ORDER BY revenue DESC;
