import json
import random
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


# Configuration
ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "dashboard" / "demo_data"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Fixed seed for reproducible synthetic data, not cryptography.
rng = random.Random(42)  # nosec B311

DATES = pd.date_range("2026-11-01", periods=30)

VIDEOS = [
    ("demo_001", "Product Introduction", 180),
    ("demo_002", "Customer Success Story", 240),
    ("demo_003", "Product Demonstration", 360),
    ("demo_004", "Getting Started Guide", 300),
    ("demo_005", "Marketing Campaign", 120),
    ("demo_006", "Training and Tutorial", 420),
]

datasets = {}


# 1. Generate daily video activity
activity = []

for date in DATES:
    for media_id, media_name, duration in VIDEOS:
        loads = rng.randint(100, 600)
        plays = round(loads * rng.uniform(0.15, 0.45))
        engagement = rng.uniform(0.35, 0.85)

        hours = plays * duration * engagement / 3600

        activity.append({
            "engagement_date": date,
            "media_id": media_id,
            "media_name": media_name,
            "duration_seconds": duration,
            "total_loads": loads,
            "total_plays": plays,
            "total_hours_watched": hours,
        })

activity = pd.DataFrame(activity)


# 2. Executive Overview
executive = (
    activity.groupby(
        ["media_id", "media_name", "duration_seconds"],
        as_index=False,
    )
    .agg(
        total_loads=("total_loads", "sum"),
        total_plays=("total_plays", "sum"),
        total_hours_watched=("total_hours_watched", "sum"),
    )
)

executive["play_rate_pct"] = (
    executive["total_plays"]
    / executive["total_loads"] * 100
)

datasets["executive_overview"] = executive


# 3. Daily Engagement
daily = (
    activity.groupby("engagement_date", as_index=False)
    .agg(
        total_videos=("media_id", "nunique"),
        total_loads=("total_loads", "sum"),
        total_plays=("total_plays", "sum"),
        total_hours_watched=("total_hours_watched", "sum"),
    )
)

daily["play_rate_pct"] = (
    daily["total_plays"] / daily["total_loads"] * 100
)

datasets["daily_engagement"] = daily


# 4. Synthetic Visitor Engagement
visitors = []

locations = [
    ("United States", "South Carolina"),
    ("United States", "California"),
    ("United Kingdom", "England"),
    ("Canada", "Ontario"),
    ("Germany", "Berlin"),
    ("Australia", "Victoria"),
]

for i in range(1, 1501):
    plays = rng.randint(0, 12)
    loads = plays + rng.randint(1, 15)

    segment = (
        "Highly Engaged" if plays >= 8
        else "Engaged" if plays >= 3
        else "Low Engagement" if plays >= 1
        else "No Engagement"
    )

    mobile = rng.choice([True, False])

    platform = (
        rng.choice(["Android", "iOS"])
        if mobile
        else rng.choice(["Windows", "macOS", "Linux"])
    )

    browser = rng.choice(
        ["Chrome", "Safari", "Firefox", "Edge"]
    )

    country, region = rng.choice(locations)

    created = DATES[rng.randint(0, 20)]
    last_active = created + pd.Timedelta(
        days=rng.randint(0, 9)
    )

    visitors.append({
        "visitor_id": f"synthetic_{i:05d}",
        "created_at": created,
        "last_active_at": last_active,
        "load_count": loads,
        "play_count": plays,
        "browser": browser,
        "platform": platform,
        "mobile": mobile,
        "viewing_events": plays,
        "videos_watched": min(plays, rng.randint(1, 6)),
        "first_view": created if plays else pd.NaT,
        "last_view": last_active if plays else pd.NaT,
        "visitor_segment": segment,
        "country": country,
        "region": region,
        "device_type": "Mobile" if mobile else "Desktop",
    })

visitors = pd.DataFrame(visitors)

visitor_columns = [
    "visitor_id",
    "created_at",
    "last_active_at",
    "load_count",
    "play_count",
    "browser",
    "platform",
    "mobile",
    "viewing_events",
    "videos_watched",
    "first_view",
    "last_view",
    "visitor_segment",
]

datasets["visitor_engagement"] = visitors[visitor_columns]


# 5. Geographical Performance
geography = (
    visitors.groupby(["country", "region"], as_index=False)
    .agg(
        unique_visitors=("visitor_id", "nunique"),
        total_viewing_events=("viewing_events", "sum"),
        videos_watched=("videos_watched", "sum"),
    )
)

datasets["geographical_performance"] = geography


# 6. Device and Browser Analysis
devices = (
    visitors.groupby(
        ["browser", "platform", "device_type"],
        as_index=False,
    )
    .agg(
        unique_visitors=("visitor_id", "nunique"),
        total_viewing_events=("viewing_events", "sum"),
        videos_watched=("videos_watched", "sum"),
    )
)

datasets["device_browser_analysis"] = devices


# 7. Engagement and Retention
retention = executive.rename(columns={
    "total_loads": "load_count",
    "total_plays": "play_count",
    "total_hours_watched": "hours_watched",
}).copy()

retention["visitor_count"] = [
    min(plays, rng.randint(500, 1200))
    for plays in retention["play_count"]
]

retention["avg_watch_seconds"] = (
    retention["hours_watched"] * 3600
    / retention["play_count"]
)

retention["avg_watch_duration_pct"] = (
    retention["avg_watch_seconds"]
    / retention["duration_seconds"] * 100
)

retention["engagement_raw"] = (
    retention["avg_watch_duration_pct"] / 100
)

retention["extracted_at"] = DATES[-1]

datasets["engagement_retention"] = retention


# 8. Latest Media Statistics
latest = retention[[
    "media_id",
    "load_count",
    "play_count",
    "hours_watched",
    "visitor_count",
    "extracted_at",
]].copy()

latest["play_rate"] = retention["play_rate_pct"] / 100
latest["engagement"] = retention["engagement_raw"]

datasets["latest_media_statistics"] = latest


# 9. Validate generated datasets
if not (len(datasets) == 7):
    raise ValueError('Data quality validation failed at original line 254')

if not (executive["media_id"].is_unique):
    raise ValueError('Data quality validation failed at original line 256')
if not (visitors["visitor_id"].is_unique):
    raise ValueError('Data quality validation failed at original line 257')

if not (executive["total_loads"].sum() == daily["total_loads"].sum()):
    raise ValueError('Data quality validation failed at original line 259')
if not (executive["total_plays"].sum() == daily["total_plays"].sum()):
    raise ValueError('Data quality validation failed at original line 260')

if not (executive["play_rate_pct"].between(0, 100).all()):
    raise ValueError('Data quality validation failed at original line 262')
if not (retention["engagement_raw"].between(0, 1).all()):
    raise ValueError('Data quality validation failed at original line 263')

if not (geography["total_viewing_events"].sum()     == visitors["viewing_events"].sum()):
    raise ValueError('Data quality validation failed at original line 265')

if not (devices["total_viewing_events"].sum()     == visitors["viewing_events"].sum()):
    raise ValueError('Data quality validation failed at original line 270')

for name, df in datasets.items():
    if df.empty:
        raise ValueError(f"Empty dataset: {name}")


# 10. Export Parquet datasets
record_counts = {}

print("\n=== GENERATING PORTFOLIO DEMO DATA ===\n")

for name, df in datasets.items():
    path = OUTPUT_DIR / f"{name}.parquet"

    df.to_parquet(
        path,
        engine="pyarrow",
        index=False,
        compression="snappy",
    )

    record_counts[name] = len(df)

    print(f"[SUCCESS] {path.name}: {len(df):,} records")


# 11. Snapshot metadata
metadata = {
    "mode": "portfolio_demo",
    "data_source": "synthetic",
    "contains_production_data": False,
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "reporting_start": str(DATES[0].date()),
    "reporting_end": str(DATES[-1].date()),
    "random_seed": 42,
    "total_datasets": len(datasets),
    "record_counts": record_counts,
    "limitations": [
        "All records are fictional.",
        "No production data was accessed.",
        "Visitor and media activity are independently simulated.",
        "Metrics are for demonstration purposes only.",
    ],
}

metadata_path = OUTPUT_DIR / "snapshot_metadata.json"

metadata_path.write_text(
    json.dumps(metadata, indent=4),
    encoding="utf-8",
)

print("\n[SUCCESS] snapshot_metadata.json")
print("[SUCCESS] All validation checks passed.")
print(f"[SUCCESS] Output directory: {OUTPUT_DIR}")
print("\nPortfolio demo data generation completed.")