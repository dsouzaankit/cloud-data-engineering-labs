# Cloud data engineering labs

Eleven small data engineering projects on AWS, Azure, Databricks and Microsoft Fabric, covering batch ETL,
incremental loads, event-driven ingestion, streaming and lakehouse tables.

They are my worked solutions to the guided [DataVidhya cloud labs](https://datavidhya.com/labs/), run in
temporary sandbox accounts in December 2026. Each folder holds the code or pipeline definitions, the small
input files, and a README with the results, any differences from the lab, and how to run it again.

## AWS

| Project | What it does | Services |
|---|---|---|
| [glue-etl-pyspark](glue-etl-pyspark/) | Turns raw sales CSV into typed Parquet and reports revenue | Glue, PySpark, Athena, S3 |
| [glue-studio-visual-etl](glue-studio-visual-etl/) | Filters and reshapes customer data with a visual ETL job | Glue Studio, Athena, S3 |
| [glue-crawler-catalog](glue-crawler-catalog/) | Catalogs CSV and JSON files, then fixes a wrongly guessed column type | Glue crawler, Data Catalog, Athena |
| [athena-iceberg-lakehouse_hard](athena-iceberg-lakehouse_hard/) | Updates, deletes and time travel on an Iceberg table | Athena, Iceberg, S3 |
| [sqs-lambda-decoupling](sqs-lambda-decoupling/) | Processes orders from a queue and isolates bad messages | SQS, Lambda, dead-letter queue |

## Azure, Databricks and Fabric

| Project | What it does | Services |
|---|---|---|
| [adf-incremental-load-watermark](adf-incremental-load-watermark/) | Copies only changed rows from a database to the lake | Data Factory, Azure SQL, Data Lake |
| [adf-storage-event-trigger](adf-storage-event-trigger/) | Starts a pipeline when a file lands | Data Factory, Event Grid, Data Lake |
| [event-hubs-stream-analytics-realtime](event-hubs-stream-analytics-realtime/) | Counts orders and revenue per city every minute | Event Hubs, Stream Analytics |
| [databricks-medallion-bronze-silver](databricks-medallion-bronze-silver/) | Builds bronze and silver tables, with quarantine and schema evolution | Databricks, Auto Loader, Delta Lake |
| [databricks-delta-time-travel-merge](databricks-delta-time-travel-merge/) | Merges daily changes, then recovers from a bad update | Databricks, Delta Lake |
| [fabric-lakehouse-onelake-shortcut](fabric-lakehouse-onelake-shortcut/) | Cleans store sales and calculates margin without copying the raw files | Fabric, OneLake, Dataflow Gen2 |

## Notes

- Bucket, database and queue names belong to sandbox sessions that have ended. Replace them, and any
  `<placeholders>`, with your own.
- The lab scenarios and sample data come from DataVidhya; the names and emails in the data are made up.
