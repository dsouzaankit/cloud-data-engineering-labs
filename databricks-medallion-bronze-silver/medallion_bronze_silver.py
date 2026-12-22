# Databricks notebook source
# Bronze and silver layers for an online store's order events.
# Import this file into a Databricks workspace to get a notebook, then run the cells in order.
# Needs Unity Catalog, and compute in dedicated (single user) or standard access mode.

# COMMAND ----------

# 1. Confirm the catalog and runtime
spark.sql("SELECT current_catalog(), current_version()").show()

# COMMAND ----------

# 2. One schema per layer, plus a volume where raw files land
catalog = spark.sql("SELECT current_catalog()").first()[0]
spark.sql("CREATE SCHEMA IF NOT EXISTS bronze")
spark.sql("CREATE SCHEMA IF NOT EXISTS silver")
spark.sql("CREATE VOLUME IF NOT EXISTS bronze.landing")
landing = f"/Volumes/{catalog}/bronze/landing"
print("catalog:", catalog)
print("landing volume:", landing)

# COMMAND ----------

# 3. Land day one (stands in for the order app dropping a file)
import os, urllib.request

SUPPLIER = "https://raw.githubusercontent.com/dsouzaankit/cloud-data-engineering-labs/main/databricks-medallion-bronze-silver/input%20datasets/"

def land(file_name):
    os.makedirs(f"{landing}/orders", exist_ok=True)
    urllib.request.urlretrieve(SUPPLIER + file_name, f"{landing}/orders/{file_name}")
    print("landed", file_name)

land("orders_2026-09-21.json")
display(dbutils.fs.ls(f"{landing}/orders"))

# COMMAND ----------

# 4. Bronze: load only new files, keep every value as text, record where each row came from
from pyspark.sql import functions as F

def load_bronze():
    (spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.schemaLocation", f"{landing}/_schemas/orders")
        .load(f"{landing}/orders")
        .withColumn("_source_file", F.col("_metadata.file_path"))
        .withColumn("_ingested_at", F.current_timestamp())
        .writeStream
        .option("checkpointLocation", f"{landing}/_checkpoints/bronze_orders")
        .option("mergeSchema", "true")
        .trigger(availableNow=True)
        .toTable("bronze.orders")
        .awaitTermination())

load_bronze()
display(spark.table("bronze.orders"))

# COMMAND ----------

# 5. Silver: typed, tidy, one row per order; rows that fail the checks go to quarantine
from pyspark.sql.window import Window

def build_silver():
    typed = (spark.table("bronze.orders")
        .withColumn("order_id", F.expr("try_cast(order_id AS INT)"))
        .withColumn("quantity", F.expr("try_cast(quantity AS INT)"))
        .withColumn("amount", F.expr("try_cast(amount AS DECIMAL(10,2))"))
        .withColumn("city", F.initcap(F.trim("city")))
        .withColumn("event_time", F.coalesce(
            F.expr("try_to_timestamp(event_time, \"yyyy-MM-dd'T'HH:mm:ssX\")"),
            F.expr("try_to_timestamp(event_time, 'dd/MM/yyyy HH:mm:ss')"))))

    is_bad = F.col("order_id").isNull() | F.col("amount").isNull() | F.col("event_time").isNull()

    typed.filter(is_bad).write.mode("overwrite").option("overwriteSchema", "true").saveAsTable("silver.orders_quarantine")

    latest_first = Window.partitionBy("order_id").orderBy(F.col("event_time").desc(), F.col("_ingested_at").desc())
    (typed.filter(~is_bad)
        .withColumn("_rn", F.row_number().over(latest_first))
        .filter("_rn = 1")
        .drop("_rn", "_rescued_data")
        .write.mode("overwrite").option("overwriteSchema", "true")
        .saveAsTable("silver.orders"))

def show_counts():
    print("bronze:", spark.table("bronze.orders").count(),
          "| silver:", spark.table("silver.orders").count(),
          "| quarantine:", spark.table("silver.orders_quarantine").count())

build_silver()
show_counts()  # expected after day one: 9 | 5 | 2
display(spark.table("silver.orders").orderBy("order_id"))

# COMMAND ----------

# 6. The quarantined rows and the file they came from
display(spark.table("silver.orders_quarantine").select("order_id", "customer_id", "amount", "event_time", "_source_file"))

# COMMAND ----------

# 7. Day two adds coupon_code. THIS CELL IS MEANT TO FAIL the first time with
#    UNKNOWN_FIELD_EXCEPTION: Auto Loader saves the new column, then stops.
land("orders_2026-09-22.json")
load_bronze()

# COMMAND ----------

# 8. The retry: succeeds with the updated schema and loads only the new file
load_bronze()
display(spark.table("bronze.orders").groupBy("_source_file").count())  # expected: 9 and 4

# COMMAND ----------

# 9. Rebuild silver with the new column
build_silver()
show_counts()  # expected after day two: 13 | 8 | 2
display(spark.table("silver.orders").orderBy("order_id"))

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE HISTORY bronze.orders
