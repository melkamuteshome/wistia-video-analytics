
import os
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from dotenv import load_dotenv
from wistia_client import WistiaClient

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

API_TOKEN = os.environ["WISTIA_API_TOKEN"]

MEDIA_IDS = [
    media_id.strip()
    for media_id in os.environ["WISTIA_MEDIA_IDS"].split(",")
    if media_id.strip()
]

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "raw"
STATE_FILE = ROOT / "data" / "watermark.json"

LOOKBACK_DAYS = 30
OVERLAP_DAYS = 2
PAGE_SIZE = 100
MAX_PAGES = 10000


def save_json(path, data):

    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(".tmp")

    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    temporary_path.replace(path)


def get_date_range():

    today = datetime.now(timezone.utc).date()
    end_date = today - timedelta(days=1)

    if STATE_FILE.exists():

        with STATE_FILE.open(encoding="utf-8") as file:
            state = json.load(file)

        previous_date = datetime.fromisoformat(
            state["last_successful_date"]
        ).date()

        start_date = previous_date - timedelta(
            days=OVERLAP_DAYS
        )

    else:
        start_date = today - timedelta(
            days=LOOKBACK_DAYS
        )

    return start_date.isoformat(), end_date.isoformat()


def extract_events(client, media_id, start_date, end_date):

    events = {}

    for page in range(1, MAX_PAGES + 1):

        records = client.get_events_page(
            media_id=media_id,
            start_date=start_date,
            end_date=end_date,
            page=page,
            per_page=PAGE_SIZE
        )

        if not isinstance(records, list):
            raise ValueError("Unexpected events response")

        logger.info(
            "Media %s | Page %s | Records %s",
            media_id, page, len(records)
        )

        if not records:
            return list(events.values())

        previous_count = len(events)

        for record in records:

            if record.get("media_id") != media_id:
                raise ValueError("Unexpected media ID")

            event_key = record["event_key"]

            events[event_key] = record

        if len(events) == previous_count:
            raise RuntimeError(
                "Pagination returned no new events"
            )

    raise RuntimeError("Maximum page limit exceeded")


def run_ingestion():

    extracted_at = datetime.now(timezone.utc)
    run_id = uuid4().hex

    start_date, end_date = get_date_range()

    output_dir = (
        DATA_DIR
        / f"ingestion_date={extracted_at.date()}"
        / f"run_id={run_id}"
    )

    logger.info(
        "Extraction window: %s to %s",
        start_date, end_date
    )

    client = WistiaClient(API_TOKEN)

    metadata_records = []
    media_stats_records = []
    daily_stats_records = []
    event_records = []
    visitor_records = []

    try:

        for media_id in MEDIA_IDS:

            logger.info("Processing media: %s", media_id)

            metadata = client.get_media_metadata(media_id)

            metadata_records.append({
                **metadata,
                "extracted_at": extracted_at.isoformat()
            })

            stats = client.get_media_stats(media_id)

            media_stats_records.append({
                **stats,
                "media_id": media_id,
                "extracted_at": extracted_at.isoformat()
            })

            daily_stats = client.get_daily_stats(
                media_id, start_date, end_date
            )

            for record in daily_stats:

                daily_stats_records.append({
                    **record,
                    "media_id": media_id,
                    "extracted_at": extracted_at.isoformat()
                })

            events = extract_events(
                client,
                media_id,
                start_date,
                end_date
            )

            event_records.extend(events)

        # Extract unique visitors associated with events

        visitor_keys = {
            event["visitor_key"]
            for event in event_records
            if event.get("visitor_key")
        }

        logger.info(
            "Unique visitors to extract: %s",
            len(visitor_keys)
        )

        for visitor_key in sorted(visitor_keys):

            visitor = client.get_visitor(visitor_key)

            visitor_records.append({
                **visitor,
                "extracted_at": extracted_at.isoformat()
            })

        datasets = {
            "media_metadata": metadata_records,
            "media_statistics": media_stats_records,
            "daily_statistics": daily_stats_records,
            "viewing_events": event_records,
            "visitors": visitor_records
        }

        counts = {}

        for name, records in datasets.items():

            save_json(
                output_dir / f"{name}.json",
                records
            )

            counts[name] = len(records)

            logger.info(
                "%s: %s records saved",
                name, len(records)
            )

        manifest = {
            "run_id": run_id,
            "status": "SUCCESS",
            "extracted_at": extracted_at.isoformat(),
            "start_date": start_date,
            "end_date": end_date,
            "record_counts": counts
        }

        save_json(
            output_dir / "manifest.json",
            manifest
        )

        # Advance watermark only after all files are saved

        save_json(
            STATE_FILE,
            {
                "last_successful_date": end_date,
                "last_run_id": run_id
            }
        )

        logger.info("Ingestion completed successfully")
        logger.info("Watermark updated: %s", end_date)

    except Exception:

        logger.error(
            "Ingestion failed. Watermark not advanced."
        )

        raise

    finally:
        client.close()


if __name__ == "__main__":
    run_ingestion()
