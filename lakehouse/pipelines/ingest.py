import os
import datetime
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
ACCESS = os.getenv("MINIO_ROOT_USER", "minioadmin")
SECRET = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin")
BUCKET = os.getenv("LAKE_BUCKET", "cityflow")
BASE = f"s3a://{BUCKET}"
ZONES = {z: f"{BASE}/{z}" for z in ("raw", "staging", "curated", "consumption")}


def build_spark():
    return (
        SparkSession.builder
        .appName("cityflow-lakehouse")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.hadoop.fs.s3a.endpoint", f"http://{ENDPOINT}")
        .config("spark.hadoop.fs.s3a.access.key", ACCESS)
        .config("spark.hadoop.fs.s3a.secret.key", SECRET)
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        .getOrCreate()
    )


def sample_events(spark):
    now = datetime.datetime.now(datetime.timezone.utc)
    rows = [
        (i,["bike", "scooter", "car"][i % 3],
         ["Bastille", "Chatelet", "Republique", "Nation", "Gare de Lyon"][i % 5],
         max(0, 100 - i * 7), "ok" if i % 4 else "panne", now)
         for i in range (1, 21)
    ]
    return spark.createDataFrame(
        rows, ["vehicle_id", "type", "zone", "battery_pct", "status", "ts"]
    )


def to_raw(df):
    (df.withColumn("ingested_at", F.current_timestamp())
       .write.format("delta").mode("append").save(ZONES["raw"]))


def to_staging(spark):
    raw = spark.read.format("delta").load(ZONES["raw"])
    staged = (
        raw.dropDuplicates(["vehicle_id", "ts"])
        .withColumn("battery_pct", F.col("battery_pct").cast("int"))
        .withColumn("day", F.to_date("ts"))
    )
    staged.write.format("delta").mode("overwrite").save(ZONES["staging"])


def to_curated(spark):
    staged = spark.read.format("delta").load(ZONES["staging"])
    curated = (
        staged.groupBy("zone", "day")
        .agg(
            F.count("*").alias("evenements"),
            F.avg("battery_pct").alias("batterie_moyenne"),
            F.sum(F.when(F.col("status") == "panne", 1).otherwise(0)).alias("pannes"),
        )
    )
    (curated.write.format("delta").mode("overwrite")
     .partitionBy("day").save(ZONES["curated"]))



def to_consumption(spark):
    curated = spark.read.format("delta").load(ZONES["curated"])
    kpi = curated.select(
        "zone", "day", "evenements", "pannes",
        F.round("batterie_moyenne", 1).alias("batterie_moyenne"),
    )
    kpi.write.format("delta").mode("overwrite").save(ZONES["consumption"])



def demo_time_travel(spark):
    try:
        hist = spark.sql(f"DESCRIBE HISTORY delta.`{ZONES['raw']}`")
        hist.select("version", "timestamp", "operation").show(truncate=False)
        v0 = spark.read.format("delta").option("versionAsOf", 0).load(ZONES["raw"])
        print(f"[lake] raw version 0 : {v0.count()} lignes", flush=True)
    except Exception as exc :
        print(f"[lake] time-travel non demontre({exc})", flush=True)



def main():
    spark = build_spark()
    spark.sparkContext.setLogLevel("WARN")
    to_raw(sample_events(spark))
    to_staging(spark)
    to_curated(spark)
    to_consumption(spark)
    print("[lake] 4 zones ecrites sur MinIO (raw -> staging -> curated -> consumption)", flush=True)
    demo_time_travel(spark)
    spark.stop()


if __name__ == "__main__":
    main()
