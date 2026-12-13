
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window
import argparse

# 1. Configuration
parser = argparse.ArgumentParser()
parser.add_argument("--input", default="data/raw")
parser.add_argument("--output", default="data/processed")
args, _ = parser.parse_known_args()

spark = (
    SparkSession.builder
    .appName("WistiaAnalyticsETL")
    .config("spark.sql.session.timeZone", "UTC")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

RAW = args.input.rstrip("/")
OUTPUT = args.output.rstrip("/")


# 2. Read raw JSON files
def read_json(name):
    return (
        spark.read
        .option("multiLine", "true")
        .option("mode", "FAILFAST")
        .json(f"{RAW}/{name}.json")
    )


media = read_json("media_metadata")
statistics = read_json("media_statistics")
daily = read_json("daily_statistics")
events = read_json("viewing_events")
visitors = read_json("visitors")


# 3. Deduplication function
def latest_record(df, keys, order_column):
    window = Window.partitionBy(*keys).orderBy(
        F.col(order_column).desc_nulls_last()
    )

    return (
        df.withColumn("_rn", F.row_number().over(window))
        .filter(F.col("_rn") == 1)
        .drop("_rn")
    )


def visitor_id(column):
    return F.sha2(F.col(column).cast("string"), 256)


# 4. Media dimension
dim_media = media.select(
    F.col("hashed_id").alias("media_id"),
    F.col("id").alias("source_media_id"),
    F.col("name").alias("media_name"),
    F.col("type").alias("media_type"),
    F.col("duration").cast("double").alias("duration_seconds"),
    F.col("status"),
    F.col("archived"),
    F.col("project.name").alias("project_name"),
    F.to_timestamp("created").alias("created_at"),
    F.to_timestamp("updated").alias("updated_at"),
    F.to_timestamp("extracted_at").alias("extracted_at")
)

dim_media = latest_record(
    dim_media, ["media_id"], "extracted_at"
)


# 5. Visitor dimension
dim_visitor = visitors.select(
    visitor_id("visitor_key").alias("visitor_id"),
    F.to_timestamp("created_at").alias("created_at"),
    F.to_timestamp("last_active_at").alias("last_active_at"),
    F.col("load_count").cast("long"),
    F.col("play_count").cast("long"),
    F.col("user_agent_details.browser").alias("browser"),
    F.col("user_agent_details.platform").alias("platform"),
    F.col("user_agent_details.mobile").alias("mobile"),
    F.to_timestamp("extracted_at").alias("extracted_at")
)

dim_visitor = latest_record(
    dim_visitor, ["visitor_id"], "extracted_at"
)


# 6. Daily statistics fact table
fact_daily = daily.select(
    F.col("media_id"),
    F.to_date("date").alias("date"),
    F.col("load_count").cast("long"),
    F.col("play_count").cast("long"),
    F.col("hours_watched").cast("double"),
    F.to_timestamp("extracted_at").alias("extracted_at")
)

fact_daily = latest_record(
    fact_daily, ["media_id", "date"], "extracted_at"
)

fact_daily = fact_daily.withColumn(
    "play_rate",
    F.when(
        F.col("load_count") > 0,
        F.col("play_count") / F.col("load_count")
    )
)


# 7. Media statistics fact table
fact_media = statistics.select(
    F.col("media_id"),
    F.col("load_count").cast("long"),
    F.col("play_count").cast("long"),
    F.col("play_rate").cast("double"),
    F.col("hours_watched").cast("double"),
    F.col("engagement").cast("double"),
    F.col("visitors").cast("long").alias("visitor_count"),
    F.to_timestamp("extracted_at").alias("extracted_at")
).dropDuplicates(["media_id", "extracted_at"])


# 8. Viewing events fact table
fact_events = events.select(
    F.sha2(F.col("event_key"), 256).alias("event_key"),
    F.col("media_id"),
    visitor_id("visitor_key").alias("visitor_id"),
    F.to_timestamp("received_at").alias("received_at"),
    F.col("country"),
    F.col("region"),
    F.col("percent_viewed").cast("double"),
    F.col("conversion_type"),
    F.col("user_agent_details.browser").alias("browser"),
    F.col("user_agent_details.platform").alias("platform"),
    F.col("user_agent_details.mobile").alias("mobile")
)

fact_events = latest_record(
    fact_events, ["event_key"], "received_at"
)

fact_events = fact_events.withColumn(
    "event_date", F.to_date("received_at")
)


# 9. Data quality validation
def validate(df, name, keys):
    total = df.count()
    null_condition = F.lit(False)

    for key in keys:
        null_condition = null_condition | F.col(key).isNull()

    null_keys = df.filter(null_condition).count()

    duplicates = (
        df.groupBy(*keys)
        .count()
        .filter(F.col("count") > 1)
        .count()
    )

    print(
        f"{name}: records={total}, "
        f"null_keys={null_keys}, "
        f"duplicate_keys={duplicates}"
    )

    if null_keys > 0 or duplicates > 0:
        raise ValueError(f"Data quality failure: {name}")


tables = {
    "dim_media": (dim_media, ["media_id"]),
    "dim_visitor": (dim_visitor, ["visitor_id"]),
    "fact_daily_statistics": (
        fact_daily, ["media_id", "date"]
    ),
    "fact_media_statistics": (
        fact_media, ["media_id", "extracted_at"]
    ),
    "fact_viewing_events": (
        fact_events, ["event_key"]
    )
}

print("\n========== DATA QUALITY REPORT ==========")

for name, (df, keys) in tables.items():
    validate(df, name, keys)


# 10. Referential integrity
for name, df in [
    ("fact_daily_statistics", fact_daily),
    ("fact_media_statistics", fact_media),
    ("fact_viewing_events", fact_events)
]:
    orphan_count = df.join(
        dim_media.select("media_id"),
        "media_id",
        "left_anti"
    ).count()

    print(f"{name}: orphan media records={orphan_count}")

    if orphan_count > 0:
        raise ValueError(f"Media relationship failure: {name}")

orphan_visitors = fact_events.join(
    dim_visitor.select("visitor_id"),
    "visitor_id",
    "left_anti"
).count()

print(f"Orphan visitor records={orphan_visitors}")

if orphan_visitors > 0:
    raise ValueError("Visitor relationship failure")


# 11. Write Parquet tables
print("\n========== WRITING PARQUET ==========")

for name, (df, keys) in tables.items():
    path = f"{OUTPUT}/{name}"
    df.write.mode("overwrite").parquet(path)
    print(f"SUCCESS: {path}")

print("\nWISTIA ETL COMPLETED SUCCESSFULLY")

spark.stop()
