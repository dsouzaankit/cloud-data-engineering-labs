"""AWS Glue job sales-curate-job: raw sales CSV -> typed, completed-only Parquet."""
import sys

from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from pyspark.sql import functions as F

BUCKET = "glue-etl-lab-bucket-4wl7zx"  # changes every session
SOURCE = f"s3://{BUCKET}/raw/sales_transactions/"
TARGET = f"s3://{BUCKET}/curated/sales_transactions/"

args = getResolvedOptions(sys.argv, ["JOB_NAME"])
glue_context = GlueContext(SparkContext.getOrCreate())
spark = glue_context.spark_session
job = Job(glue_context)
job.init(args["JOB_NAME"], args)

# CSV has no types, so every column arrives as a string.
orders = spark.read.csv(SOURCE, header=True)

completed = orders.where(F.col("status") == "completed")
typed = completed.withColumn(
    "quantity", F.col("quantity").cast("int")
).withColumn("unit_price", F.col("unit_price").cast("double"))
curated = typed.withColumn(
    "total_amount", F.round(F.col("quantity") * F.col("unit_price"), 2)
)

# Overwrite keeps re-runs from duplicating data.
curated.write.parquet(TARGET, mode="overwrite")

job.commit()
