import os
import json
import logging
import boto3

from datetime import datetime, timedelta, timezone
from uuid import uuid4
from botocore.exceptions import ClientError
from wistia_client import WistiaClient


logger = logging.getLogger()
logger.setLevel(logging.INFO)

REGION = os.getenv("AWS_REGION", "us-east-1")

BUCKET_NAME = os.getenv(
    "S3_BUCKET",
    "wistia-video-analytics-melkamu"
)

SECRET_NAME = os.getenv(
    "SECRET_NAME",
    "wistia/api/credentials"
)

STATE_KEY = "state/watermark.json"
GLUE_JOB_NAME = os.getenv(
    "GLUE_JOB_NAME",
    "wistia-video-analytics-etl"
)

LOOKBACK_DAYS = 30
OVERLAP_DAYS = 2
PAGE_SIZE = 100
MAX_PAGES = 10000

s3 = boto3.client("s3", region_name=REGION)

secrets_manager = boto3.client(
    "secretsmanager",
    region_name=REGION
)
glue = boto3.client(
    "glue",
    region_name=REGION
)

def get_credentials():

    response = secrets_manager.get_secret_value(
        SecretId=SECRET_NAME
    )

    return json.loads(response["SecretString"])


def save_json(key, data):

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=key,
        Body=json.dumps(
            data,
            ensure_ascii=False
        ).encode("utf-8"),
        ContentType="application/json"
    )


def read_watermark():

    try:

        response = s3.get_object(
            Bucket=BUCKET_NAME,
            Key=STATE_KEY
        )

        return json.loads(
            response["Body"].read()
        )

    except ClientError as error:

        if error.response["Error"]["Code"] in (
            "NoSuchKey", "404"
        ):
            return None

        raise


def get_date_range():

    today = datetime.now(timezone.utc).date()

    end_date = today - timedelta(days=1)

    state = read_watermark()

    if state:

        previous_date = datetime.fromisoformat(
            state["last_successful_date"]
        ).date()

        if previous_date > end_date:
            raise ValueError("Invalid future watermark")

        start_date = previous_date - timedelta(
            days=OVERLAP_DAYS
        )

    else:

        start_date = today - timedelta(
            days=LOOKBACK_DAYS
        )

    return (
        start_date.isoformat(),
        end_date.isoformat()
    )


def extract_events(
    client, media_id, start_date, end_date
):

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
            raise ValueError(
                "Unexpected events response"
            )

        logger.info(
            "Media %s | Page %s | Records %s",
            media_id,
            page,
            len(records)
        )

        if not records:
            return list(events.values())

        previous_count = len(events)

        for record in records:

            if record.get("media_id") != media_id:
                raise ValueError(
                    "Unexpected media ID"
                )

            events[record["event_key"]] = record

        if len(events) == previous_count:

            raise RuntimeError(
                "Pagination returned no new events"
            )

    raise RuntimeError(
        "Maximum page limit exceeded"
    )


def lambda_handler(event, context):

    credentials = get_credentials()

    api_token = credentials["WISTIA_API_TOKEN"]

    media_ids = [
        media_id.strip()
        for media_id in os.environ[
            "WISTIA_MEDIA_IDS"
        ].split(",")
        if media_id.strip()
    ]

    if not media_ids:
        raise ValueError("No media IDs configured")

    extracted_at = datetime.now(timezone.utc)
    run_id = uuid4().hex

    start_date, end_date = get_date_range()

    output_prefix = (
        f"raw/"
        f"ingestion_date={extracted_at.date()}/"
        f"run_id={run_id}"
    )

    logger.info(
        "Extraction window: %s to %s",
        start_date,
        end_date
    )

    client = WistiaClient(api_token)

    datasets = {
        "media_metadata": [],
        "media_statistics": [],
        "daily_statistics": [],
        "viewing_events": [],
        "visitors": []
    }

    try:

        for media_id in media_ids:

            logger.info(
                "Processing media: %s",
                media_id
            )

            metadata = client.get_media_metadata(
                media_id
            )

            datasets["media_metadata"].append({
                **metadata,
                "extracted_at": extracted_at.isoformat()
            })

            stats = client.get_media_stats(media_id)

            datasets["media_statistics"].append({
                **stats,
                "media_id": media_id,
                "extracted_at": extracted_at.isoformat()
            })

            daily_stats = client.get_daily_stats(
                media_id,
                start_date,
                end_date
            )

            for record in daily_stats:

                datasets["daily_statistics"].append({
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

            datasets["viewing_events"].extend(
                events
            )

        visitor_keys = {
            event["visitor_key"]
            for event in datasets["viewing_events"]
            if event.get("visitor_key")
        }

        for visitor_key in sorted(visitor_keys):

            visitor = client.get_visitor(
                visitor_key
            )

            datasets["visitors"].append({
                **visitor,
                "extracted_at": extracted_at.isoformat()
            })

        counts = {}

        for name, records in datasets.items():

            save_json(
                f"{output_prefix}/{name}.json",
                records
            )

            counts[name] = len(records)

            logger.info(
                "%s: %s records saved",
                name,
                len(records)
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
            f"{output_prefix}/manifest.json",
            manifest
        )

        save_json(
            STATE_KEY,
            {
                "last_successful_date": end_date,
                "last_run_id": run_id
            }
        )

        logger.info(
            "Ingestion completed successfully"
        )

        # Start Glue ETL after successful ingestion
        logger.info(
            "Starting Glue job: %s",
            GLUE_JOB_NAME
        )

        glue_response = glue.start_job_run(
            JobName=GLUE_JOB_NAME
        )

        glue_job_run_id = glue_response["JobRunId"]

        logger.info(
            "Glue job started successfully: %s",
            glue_job_run_id
        )

        return {
            "statusCode": 200,
            "run_id": run_id,
            "record_counts": counts,
            "glue_job_name": GLUE_JOB_NAME,
            "glue_job_run_id": glue_job_run_id
        }
    except Exception:

        logger.exception("Ingestion failed")

        raise

    finally:

        client.close()