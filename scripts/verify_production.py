
import boto3
import csv
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone

# ============================================================
# CONFIGURATION
# ============================================================

BUCKET = "wistia-video-analytics-melkamu"
REGION = "us-east-1"

START_DATE = datetime(2026, 12, 12).date()
END_DATE = datetime(2026, 12, 19).date()

DATASETS = [
    "media_metadata",
    "media_statistics",
    "daily_statistics",
    "viewing_events",
    "visitors",
]

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = PROJECT_ROOT / "docs" / "production_evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

s3 = boto3.client("s3", region_name=REGION)

results = []
successful_manifests = {}

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def read_json(key):
    response = s3.get_object(Bucket=BUCKET, Key=key)
    return json.loads(response["Body"].read())


def list_objects(prefix):
    paginator = s3.get_paginator("list_objects_v2")

    objects = []

    for page in paginator.paginate(
        Bucket=BUCKET,
        Prefix=prefix
    ):
        objects.extend(page.get("Contents", []))

    return objects


def find_scheduled_manifest(day):
    prefix = f"raw/ingestion_date={day}/"
    candidates = []

    for obj in list_objects(prefix):

        if not obj["Key"].endswith("/manifest.json"):
            continue

        timestamp = obj["LastModified"].astimezone(
            timezone.utc
        )

        # 11:00 UTC corresponds to 6:00 AM EST.
        if (
            timestamp.date() == day
            and timestamp.hour == 11
            and timestamp.minute < 5
        ):
            candidates.append(obj["Key"])

    if len(candidates) != 1:
        raise ValueError(
            f"Expected one scheduled manifest, "
            f"found {len(candidates)}"
        )

    return candidates[0]


def count_records(data):

    if isinstance(data, list):
        return len(data)

    if isinstance(data, dict):
        for field in ["records", "data", "results"]:
            if isinstance(data.get(field), list):
                return len(data[field])

    raise ValueError("Unsupported JSON record structure")


# ============================================================
# DAILY PRODUCTION VALIDATION
# ============================================================

print("=" * 70)
print("WISTIA PRODUCTION INGESTION VERIFICATION")
print("=" * 70)

current_date = START_DATE

while current_date <= END_DATE:

    print(f"\nVerifying {current_date}")
    print("-" * 60)

    try:
        manifest_key = find_scheduled_manifest(current_date)
        manifest = read_json(manifest_key)

        run_id = manifest["run_id"]
        status = manifest["status"]
        counts = manifest["record_counts"]

        prefix = manifest_key.rsplit("/", 1)[0]

        expected_end = str(current_date - timedelta(days=1))

        extraction_valid = (
            manifest["end_date"] == expected_end
            and manifest["start_date"] <= manifest["end_date"]
        )

        run_id_valid = prefix.endswith(f"run_id={run_id}")

        print(f"Run ID: {run_id}")
        print(f"Manifest status: {status}")
        print(
            f"Extraction window: "
            f"{manifest['start_date']} to "
            f"{manifest['end_date']}"
        )

        day_passed = True

        for dataset in DATASETS:

            expected = counts.get(dataset)
            actual = None
            error = ""

            try:
                data = read_json(f"{prefix}/{dataset}.json")
                actual = count_records(data)

                passed = (
                    status == "SUCCESS"
                    and extraction_valid
                    and run_id_valid
                    and type(expected) is int
                    and expected >= 0
                    and expected == actual
                )

            except Exception as exc:
                passed = False
                error = str(exc)

            if not passed:
                day_passed = False

            result = "PASS" if passed else "FAIL"

            results.append({
                "ingestion_date": str(current_date),
                "run_id": run_id,
                "dataset": dataset,
                "manifest_status": status,
                "extraction_start": manifest["start_date"],
                "extraction_end": manifest["end_date"],
                "extraction_valid": extraction_valid,
                "manifest_count": expected,
                "actual_count": actual,
                "validation": result,
                "error": error,
            })

            print(
                f"{dataset:20} "
                f"Expected: {str(expected):5} "
                f"Actual: {str(actual):5} "
                f"{result}"
            )

        if day_passed:
            successful_manifests[str(current_date)] = manifest

    except Exception as exc:

        print(f"FAILED: {exc}")

        for dataset in DATASETS:
            results.append({
                "ingestion_date": str(current_date),
                "dataset": dataset,
                "validation": "FAIL",
                "error": str(exc),
            })

    current_date += timedelta(days=1)


# ============================================================
# WATERMARK VALIDATION
# ============================================================

print("\n" + "=" * 70)
print("WATERMARK VALIDATION")
print("=" * 70)

watermark_passed = False

try:
    watermark = read_json("state/watermark.json")
    latest_manifest = successful_manifests.get(str(END_DATE))

    watermark_passed = bool(
        latest_manifest
        and watermark.get("last_successful_date")
        == latest_manifest["end_date"]
        and watermark.get("last_run_id")
        == latest_manifest["run_id"]
    )

    print(json.dumps(watermark, indent=4))

except Exception as exc:
    print(f"Watermark error: {exc}")

print(
    "Watermark validation:",
    "PASS" if watermark_passed else "FAIL"
)


# ============================================================
# EXPORT VALIDATION EVIDENCE
# ============================================================

output_file = EVIDENCE_DIR / "03_manifest_reconciliation.csv"

fields = [
    "ingestion_date",
    "run_id",
    "dataset",
    "manifest_status",
    "extraction_start",
    "extraction_end",
    "extraction_valid",
    "manifest_count",
    "actual_count",
    "validation",
    "error",
]

with output_file.open(
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)


# ============================================================
# FINAL SUMMARY
# ============================================================

passed = sum(
    row["validation"] == "PASS" for row in results
)

failed = len(results) - passed

total_records = sum(
    row.get("actual_count") or 0
    for row in results
)

expected_days = (END_DATE - START_DATE).days + 1
expected_checks = expected_days * len(DATASETS)

overall_passed = (
    len(successful_manifests) == expected_days
    and passed == expected_checks
    and failed == 0
    and watermark_passed
)

summary = {
    "expected_production_days": expected_days,
    "validated_production_days": len(successful_manifests),
    "expected_dataset_checks": expected_checks,
    "passed_checks": passed,
    "failed_checks": failed,
    "total_raw_records_read": total_records,
    "watermark_validation": (
        "PASS" if watermark_passed else "FAIL"
    ),
    "overall_status": (
        "PASS" if overall_passed else "FAIL"
    ),
}

summary_file = EVIDENCE_DIR / "production_summary.json"

with summary_file.open("w", encoding="utf-8") as file:
    json.dump(summary, file, indent=4)

print("\n" + "=" * 70)
print("FINAL PRODUCTION VALIDATION SUMMARY")
print("=" * 70)

print(f"Expected production days : {expected_days}")
print(f"Validated production days: {len(successful_manifests)}")
print(f"Expected dataset checks  : {expected_checks}")
print(f"Passed checks            : {passed}")
print(f"Failed checks            : {failed}")
print(f"Total raw records read   : {total_records}")
print(f"Watermark validation     : {summary['watermark_validation']}")
print(f"Overall status           : {summary['overall_status']}")

print(f"\nEvidence saved to: {output_file}")
print(f"Summary saved to: {summary_file}")
print("=" * 70)

raise SystemExit(0 if overall_passed else 1)
