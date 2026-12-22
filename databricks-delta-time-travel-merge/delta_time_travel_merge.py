# Databricks notebook source
# Delta Lake: keep a table correct with MERGE, then recover from a bad UPDATE with time travel.
# Import into a Databricks workspace to get a notebook, then run the cells in order.
# Cells 6 and 13 are meant to fail.

# COMMAND ----------

# 1. Schema, volume and the three order files
import os, urllib.request

catalog = spark.sql("SELECT current_catalog()").first()[0]
spark.sql("CREATE SCHEMA IF NOT EXISTS sales")
spark.sql("CREATE VOLUME IF NOT EXISTS sales.raw")
raw = f"/Volumes/{catalog}/sales/raw"

SOURCE = "https://raw.githubusercontent.com/dsouzaankit/cloud-data-engineering-labs/main/databricks-delta-time-travel-merge/input%20datasets/"
for f in ["orders_snapshot.csv", "changes_2026-09-22.csv", "changes_2026-09-23.csv"]:
    urllib.request.urlretrieve(SOURCE + f, f"{raw}/{f}")

display(dbutils.fs.ls(raw))

# COMMAND ----------

# 2. The typed Delta table, from the starting snapshot (6 orders)
from pyspark.sql import functions as F

def read_orders(file_name):
    return (spark.read.option("header", True).csv(f"{raw}/{file_name}")
        .withColumn("order_id", F.col("order_id").cast("int"))
        .withColumn("amount", F.col("amount").cast("decimal(10,2)"))
        .withColumn("updated_at", F.col("updated_at").cast("timestamp")))

read_orders("orders_snapshot.csv").write.mode("overwrite").saveAsTable("sales.orders")
display(spark.table("sales.orders").orderBy("order_id"))

# COMMAND ----------

# 3. Day one's changes: 5 rows
read_orders("changes_2026-09-22.csv").createOrReplaceTempView("changes")
display(spark.table("changes").orderBy("order_id"))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 4. Delete voided orders, update only with newer data, insert new orders
# MAGIC -- Expected: 5 affected, 2 updated, 1 deleted, 2 inserted
# MAGIC MERGE INTO sales.orders AS t
# MAGIC USING changes AS s
# MAGIC ON t.order_id = s.order_id
# MAGIC WHEN MATCHED AND s.op = 'DELETE' THEN
# MAGIC   DELETE
# MAGIC WHEN MATCHED AND s.updated_at > t.updated_at THEN
# MAGIC   UPDATE SET t.status = s.status, t.amount = s.amount, t.updated_at = s.updated_at
# MAGIC WHEN NOT MATCHED AND s.op <> 'DELETE' THEN
# MAGIC   INSERT (order_id, customer_id, product, amount, status, updated_at)
# MAGIC   VALUES (s.order_id, s.customer_id, s.product, s.amount, s.status, s.updated_at);
# MAGIC
# MAGIC SELECT * FROM sales.orders ORDER BY order_id;

# COMMAND ----------

# 5. Day two's changes: order 1004 appears twice
read_orders("changes_2026-09-23.csv").createOrReplaceTempView("changes")
display(spark.table("changes").orderBy("order_id", "updated_at"))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 6. MEANT TO FAIL: two source rows match order 1004, and Delta won't guess which one wins
# MAGIC MERGE INTO sales.orders AS t
# MAGIC USING changes AS s
# MAGIC ON t.order_id = s.order_id
# MAGIC WHEN MATCHED AND s.op = 'DELETE' THEN
# MAGIC   DELETE
# MAGIC WHEN MATCHED AND s.updated_at > t.updated_at THEN
# MAGIC   UPDATE SET t.status = s.status, t.amount = s.amount, t.updated_at = s.updated_at
# MAGIC WHEN NOT MATCHED AND s.op <> 'DELETE' THEN
# MAGIC   INSERT (order_id, customer_id, product, amount, status, updated_at)
# MAGIC   VALUES (s.order_id, s.customer_id, s.product, s.amount, s.status, s.updated_at);

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 7. The fix: keep only the latest change per order, then merge
# MAGIC -- Expected: 2 affected, 1 updated, 0 deleted, 1 inserted
# MAGIC CREATE OR REPLACE TEMP VIEW changes_latest AS
# MAGIC SELECT *
# MAGIC FROM changes
# MAGIC QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1;
# MAGIC
# MAGIC MERGE INTO sales.orders AS t
# MAGIC USING changes_latest AS s
# MAGIC ON t.order_id = s.order_id
# MAGIC WHEN MATCHED AND s.op = 'DELETE' THEN
# MAGIC   DELETE
# MAGIC WHEN MATCHED AND s.updated_at > t.updated_at THEN
# MAGIC   UPDATE SET t.status = s.status, t.amount = s.amount, t.updated_at = s.updated_at
# MAGIC WHEN NOT MATCHED AND s.op <> 'DELETE' THEN
# MAGIC   INSERT (order_id, customer_id, product, amount, status, updated_at)
# MAGIC   VALUES (s.order_id, s.customer_id, s.product, s.amount, s.status, s.updated_at);
# MAGIC
# MAGIC SELECT * FROM sales.orders ORDER BY order_id;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 8. The deliberate mistake: no WHERE clause, so every order is cancelled
# MAGIC UPDATE sales.orders SET status = 'CANCELLED';
# MAGIC
# MAGIC SELECT status, COUNT(*) AS orders FROM sales.orders GROUP BY status;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 9. Find the mistake: an UPDATE whose predicate is []
# MAGIC SELECT version, timestamp, operation, operationParameters
# MAGIC FROM (DESCRIBE HISTORY sales.orders)
# MAGIC ORDER BY version DESC;

# COMMAND ----------

# 10. Work out the last good version instead of assuming 3, because background compaction can add
#     versions. It is the version just before the first UPDATE that had no condition.
history = spark.sql("DESCRIBE HISTORY sales.orders").orderBy("version").collect()
bad = min(h.version for h in history if h.operation == "UPDATE" and h.operationParameters.get("predicate") == "[]")
good = max(h.version for h in history if h.version < bad)
print("bad version:", bad, "| last good version:", good)
display(spark.sql(f"""
    SELECT 'now' AS table_version, status, COUNT(*) AS orders FROM sales.orders GROUP BY status
    UNION ALL
    SELECT 'version {good}', status, COUNT(*) FROM sales.orders VERSION AS OF {good} GROUP BY status
    ORDER BY table_version, status"""))

# COMMAND ----------

# 11. Put the good version back
display(spark.sql(f"RESTORE TABLE sales.orders TO VERSION AS OF {good}"))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 12. The change that was actually requested, then the history again
# MAGIC UPDATE sales.orders SET status = 'CANCELLED', updated_at = current_timestamp() WHERE order_id = 1006;
# MAGIC
# MAGIC SELECT * FROM sales.orders ORDER BY order_id;
# MAGIC
# MAGIC SELECT version, timestamp, operation, operationParameters
# MAGIC FROM (DESCRIBE HISTORY sales.orders)
# MAGIC ORDER BY version DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 13. MEANT TO FAIL: the safety check refuses to delete files newer than 168 hours
# MAGIC VACUUM sales.orders RETAIN 0 HOURS;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 14. A safe preview: lists what would be deleted (nothing yet)
# MAGIC VACUUM sales.orders RETAIN 168 HOURS DRY RUN;
