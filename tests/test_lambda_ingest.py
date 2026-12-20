import importlib
import json
import io

import pytest

from datetime import datetime, timezone, timedelta
from unittest.mock import MagicMock, patch
from botocore.exceptions import ClientError


@pytest.fixture
def ingestion(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "testing")
    monkeypatch.setenv("AWS_EC2_METADATA_DISABLED", "true")
    monkeypatch.setenv("AWS_REGION", "us-east-1")

    with patch("boto3.client"):
        module = importlib.import_module("lambda_ingest")

    monkeypatch.setattr(module, "s3", MagicMock())
    monkeypatch.setattr(module, "secrets_manager", MagicMock())
    monkeypatch.setattr(module, "glue", MagicMock())

    return module


def test_get_credentials(ingestion):
    credentials = {
        "WISTIA_API_TOKEN": "fake-test-token"
    }

    ingestion.secrets_manager.get_secret_value.return_value = {
        "SecretString": json.dumps(credentials)
    }

    assert ingestion.get_credentials() == credentials

    ingestion.secrets_manager.get_secret_value.assert_called_once_with(
        SecretId=ingestion.SECRET_NAME
    )


def test_save_json(ingestion):
    data = {"status": "success"}

    ingestion.save_json("test/data.json", data)

    ingestion.s3.put_object.assert_called_once_with(
        Bucket=ingestion.BUCKET_NAME,
        Key="test/data.json",
        Body=json.dumps(data, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json"
    )


def test_read_existing_watermark(ingestion):
    state = {
        "last_successful_date": "2026-12-10",
        "last_run_id": "test-run"
    }

    ingestion.s3.get_object.return_value = {
        "Body": io.BytesIO(json.dumps(state).encode("utf-8"))
    }

    assert ingestion.read_watermark() == state


@pytest.mark.parametrize("error_code", ["NoSuchKey", "404"])
def test_missing_watermark(ingestion, error_code):
    ingestion.s3.get_object.side_effect = ClientError(
        {"Error": {"Code": error_code}},
        "GetObject"
    )

    assert ingestion.read_watermark() is None


def test_watermark_access_denied(ingestion):
    ingestion.s3.get_object.side_effect = ClientError(
        {"Error": {"Code": "AccessDenied"}},
        "GetObject"
    )

    with pytest.raises(ClientError):
        ingestion.read_watermark()


def test_initial_date_range(ingestion):
    with patch.object(ingestion, "read_watermark", return_value=None):
        with patch.object(ingestion, "datetime") as mock_datetime:
            mock_datetime.now.return_value = datetime(
                2026, 12, 20, tzinfo=timezone.utc
            )

            start_date, end_date = ingestion.get_date_range()

    assert start_date == "2026-11-20"
    assert end_date == "2026-12-19"


def test_incremental_date_range(ingestion):
    state = {
        "last_successful_date": "2026-12-10"
    }

    with patch.object(ingestion, "read_watermark", return_value=state):
        with patch.object(ingestion, "datetime") as mock_datetime:
            mock_datetime.now.return_value = datetime(
                2026, 12, 20, tzinfo=timezone.utc
            )
            mock_datetime.fromisoformat.side_effect = datetime.fromisoformat

            start_date, end_date = ingestion.get_date_range()

    assert start_date == "2026-12-08"
    assert end_date == "2026-12-19"


def test_future_watermark(ingestion):
    future_date = (
        datetime.now(timezone.utc).date() + timedelta(days=5)
    ).isoformat()

    with patch.object(
        ingestion,
        "read_watermark",
        return_value={"last_successful_date": future_date}
    ):
        with pytest.raises(ValueError, match="Invalid future watermark"):
            ingestion.get_date_range()


def test_empty_events(ingestion):
    client = MagicMock()
    client.get_events_page.return_value = []

    result = ingestion.extract_events(
        client, "media-1", "2026-12-01", "2026-12-10"
    )

    assert result == []


def test_single_page_events(ingestion):
    client = MagicMock()

    event = {
        "event_key": "event-1",
        "media_id": "media-1"
    }

    client.get_events_page.side_effect = [[event], []]

    result = ingestion.extract_events(
        client, "media-1", "2026-12-01", "2026-12-10"
    )

    assert result == [event]
    assert client.get_events_page.call_count == 2


def test_multiple_pages_and_deduplication(ingestion):
    client = MagicMock()

    event1 = {
        "event_key": "event-1",
        "media_id": "media-1"
    }

    event2 = {
        "event_key": "event-2",
        "media_id": "media-1"
    }

    client.get_events_page.side_effect = [
        [event1],
        [event1, event2],
        []
    ]

    result = ingestion.extract_events(
        client, "media-1", "2026-12-01", "2026-12-10"
    )

    assert len(result) == 2
    assert result == [event1, event2]


def test_invalid_events_response(ingestion):
    client = MagicMock()
    client.get_events_page.return_value = {"error": "invalid"}

    with pytest.raises(ValueError, match="Unexpected events response"):
        ingestion.extract_events(
            client, "media-1", "2026-12-01", "2026-12-10"
        )


def test_invalid_media_id(ingestion):
    client = MagicMock()

    client.get_events_page.return_value = [
        {
            "event_key": "event-1",
            "media_id": "incorrect-media"
        }
    ]

    with pytest.raises(ValueError, match="Unexpected media ID"):
        ingestion.extract_events(
            client, "media-1", "2026-12-01", "2026-12-10"
        )


def test_stalled_pagination(ingestion):
    client = MagicMock()

    client.get_events_page.return_value = [
        {
            "event_key": "event-1",
            "media_id": "media-1"
        }
    ]

    with pytest.raises(
        RuntimeError,
        match="Pagination returned no new events"
    ):
        ingestion.extract_events(
            client, "media-1", "2026-12-01", "2026-12-10"
        )


def test_maximum_page_limit(ingestion, monkeypatch):
    monkeypatch.setattr(ingestion, "MAX_PAGES", 2)

    client = MagicMock()

    client.get_events_page.side_effect = [
        [{"event_key": "event-1", "media_id": "media-1"}],
        [{"event_key": "event-2", "media_id": "media-1"}]
    ]

    with pytest.raises(
        RuntimeError,
        match="Maximum page limit exceeded"
    ):
        ingestion.extract_events(
            client, "media-1", "2026-12-01", "2026-12-10"
        )


def test_empty_media_configuration(ingestion, monkeypatch):
    monkeypatch.setenv("WISTIA_MEDIA_IDS", " , ")

    with patch.object(
        ingestion,
        "get_credentials",
        return_value={"WISTIA_API_TOKEN": "fake-token"}
    ):
        with pytest.raises(ValueError, match="No media IDs configured"):
            ingestion.lambda_handler({}, None)


@pytest.fixture
def handler_setup(ingestion, monkeypatch):
    monkeypatch.setenv("WISTIA_MEDIA_IDS", "media-1")

    monkeypatch.setattr(
        ingestion,
        "get_credentials",
        MagicMock(return_value={"WISTIA_API_TOKEN": "fake-token"})
    )

    monkeypatch.setattr(
        ingestion,
        "get_date_range",
        MagicMock(return_value=("2026-12-01", "2026-12-10"))
    )

    client = MagicMock()

    client.get_media_metadata.return_value = {
        "id": "media-1"
    }

    client.get_media_stats.return_value = {
        "plays": 100
    }

    client.get_daily_stats.return_value = [
        {"date": "2026-12-01", "plays": 10}
    ]

    client.get_events_page.side_effect = [
        [{
            "event_key": "event-1",
            "media_id": "media-1",
            "visitor_key": "visitor-1"
        }],
        []
    ]

    client.get_visitor.return_value = {
        "visitor_key": "visitor-1"
    }

    monkeypatch.setattr(
        ingestion,
        "WistiaClient",
        MagicMock(return_value=client)
    )

    ingestion.glue.start_job_run.return_value = {
        "JobRunId": "test-glue-run"
    }

    return ingestion, client


def test_successful_lambda_execution(handler_setup):
    ingestion, client = handler_setup

    result = ingestion.lambda_handler({}, None)

    assert result["statusCode"] == 200
    assert result["glue_job_run_id"] == "test-glue-run"

    expected_counts = {
        "media_metadata": 1,
        "media_statistics": 1,
        "daily_statistics": 1,
        "viewing_events": 1,
        "visitors": 1
    }

    assert result["record_counts"] == expected_counts

    saved_objects = {
        call.kwargs["Key"]: json.loads(call.kwargs["Body"])
        for call in ingestion.s3.put_object.call_args_list
    }

    assert len(saved_objects) == 7

    manifest = next(
        value for key, value in saved_objects.items()
        if key.endswith("/manifest.json")
    )

    assert manifest["status"] == "SUCCESS"
    assert manifest["record_counts"] == expected_counts
    assert manifest["run_id"] == result["run_id"]

    watermark = saved_objects[ingestion.STATE_KEY]

    assert watermark["last_successful_date"] == "2026-12-10"
    assert watermark["last_run_id"] == result["run_id"]

    ingestion.glue.start_job_run.assert_called_once_with(
        JobName=ingestion.GLUE_JOB_NAME
    )

    client.close.assert_called_once()


def test_lambda_failure_cleanup(handler_setup):
    ingestion, client = handler_setup

    client.get_media_metadata.side_effect = RuntimeError(
        "Simulated API failure"
    )

    with pytest.raises(RuntimeError, match="Simulated API failure"):
        ingestion.lambda_handler({}, None)

    client.close.assert_called_once()
    ingestion.s3.put_object.assert_not_called()
    ingestion.glue.start_job_run.assert_not_called()


def test_glue_submission_failure(handler_setup):
    ingestion, client = handler_setup

    ingestion.glue.start_job_run.side_effect = RuntimeError(
        "Simulated Glue failure"
    )

    with pytest.raises(RuntimeError, match="Simulated Glue failure"):
        ingestion.lambda_handler({}, None)

    client.close.assert_called_once()

    saved_keys = [
        call.kwargs["Key"]
        for call in ingestion.s3.put_object.call_args_list
    ]

    # Documents current behavior: ingestion state is saved
    # before the downstream Glue job is submitted.
    assert ingestion.STATE_KEY in saved_keys
