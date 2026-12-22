-- Run in Athena, workgroup studio-visual-etl-<suffix>, database studio_db_<suffix>

-- Raw data as text, for the local copy of the input file
SELECT CAST(customer_id AS varchar) AS customer_id, full_name, country, signup_ts,
       CAST(lifetime_value AS varchar) AS lifetime_value, CAST(active AS varchar) AS active
FROM customers_raw
ORDER BY customers_raw.customer_id;

-- What the job should keep: January 2024 signups worth more than 100
SELECT count(*) AS kept_rows, round(sum(lifetime_value), 2) AS kept_value
FROM customers_raw
WHERE lifetime_value > 100
  AND regexp_like(signup_ts, '^2024-01');

-- Curated output
SELECT * FROM customers_curated ORDER BY customer_id;

-- Final challenge: total value per country
SELECT country, count(*) AS customers, round(sum(lifetime_value), 2) AS total_ltv
FROM customers_curated
GROUP BY country
ORDER BY total_ltv DESC;
