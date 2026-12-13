import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, IntegerType, TimestampType

KAFKA = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
TOPIC_IN = os.getenv("TOPIC_STATUS", "vehicle.status")
TOPIC_OUT = os.getenv("TOPIC_ALERTS", "vehicle.alerts")
SEUIL_BATTERIE = int(os.getenv("SEUIL_BATTERIE", "15"))
SEUIL_ZONE = int(os.getenv("SEUIL_ZONE_TENSION", "5"))

SCHEMA = StructType([
    StructField("vehicle_id", StringType()),
    StructField("type", StringType()),
    StructField("lat", DoubleType()),
    StructField("lng", DoubleType()),
    StructField("zone", StringType()),
    StructField("battery_pct", IntegerType()),
    StructField("status", StringType()),
    StructField("ts", TimestampType()),
])


def build_spark():
    return(
        SparkSession.builder
        .appName("cityflow-alerts")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )


def main():
    spark = build_spark()
    spark.sparkContext.setLogLevel("WARN")

    raw = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA)
        .option("subscribe", TOPIC_IN)
        .option("startingOffsets", "latest")
        .load()
    )

    events = (
        raw.select(F.from_json(F.col("value").cast("string"), SCHEMA).alias("e"))
        .select("e.*")
        .withWatermark("ts", "3 minutes")
    )


    unit = (
        events
        .withColumn(
            "alert", 
            F.when(F.col("status") == "panne", F.lit("PANNE"))
            .when(F.col("battery_pct") < SEUIL_BATTERIE, F.lit("BATTERIE_FAIBLE"))
            .otherwise(F.lit(None))
       )
       .filter(F.col("alert").isNotNull())
       .select(
            F.col("vehicle_id"), F.col("type"), F.col("zone"), 
            F.col("battery_pct"), F.col("status"), F.col("alert"), F.col("ts"),
        )
    )


    zone = (
        events
        .filter((F.col("status") == "panne") | (F.col("battery_pct") < SEUIL_BATTERIE))
        .groupBy(F.window("ts", "2 minutes"), F.col("zone"))
        .count()
        .filter(F.col("count") >= SEUIL_ZONE)
        .select(
            F.col("zone"), 
            F.col("count").alias("indispo"), 
            F.lit("ZONE_TENSION").alias("alert"),
            F.col("window.end").alias("ts"),
        )
    )


    def to_kafka(df, out_topic):
        return (
            df.select(
                F.to_json(F.struct("*")).alias("value")
            )
            .writeStream.format("kafka")
            .option("kafka.bootstrap.servers", KAFKA)
            .option("topic", out_topic)
            .option("checkpointLocation", f"/tmp/cityflow/ckpt_{out_topic}")
        )

    q1 = unit.writeStream.format("console").option("truncate", False).outputMode("append").start()
    q2 = to_kafka(unit, TOPIC_OUT).outputMode("append").start()
    q3 = zone.writeStream.format("console").option("truncate", False).outputMode("update").start()

    spark.streams.awaitAnyTermination()


if __name__ == "__main__":
    main()