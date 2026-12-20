import pytest
import requests
import responses

from unittest.mock import patch
from wistia_client import WistiaClient


BASE_URL = "https://api.wistia.com"
MEDIA_ID = "test-media-001"
VISITOR_KEY = "test-visitor-001"
START_DATE = "2026-12-01"
END_DATE = "2026-12-10"


@pytest.fixture
def client():
    api_client = WistiaClient("fake-test-token")
    yield api_client
    api_client.close()


@pytest.mark.parametrize("token", [None, ""])
def test_missing_api_token(token):
    with pytest.raises(
        ValueError,
        match="API token is required"
    ):
        WistiaClient(token)


def test_authentication_headers(client):
    headers = client.session.headers

    assert headers["Authorization"] == "Bearer fake-test-token"
    assert headers["Accept"] == "application/json"
    assert headers["X-Wistia-API-Version"] == "2026-03"


def test_retry_configuration(client):
    adapter = client.session.get_adapter("https://")
    retry = adapter.max_retries

    assert retry.total == 5
    assert retry.backoff_factor == 1
    assert set(retry.status_forcelist) == {
        429, 500, 502, 503, 504
    }
    assert set(retry.allowed_methods) == {"GET"}
    assert retry.respect_retry_after_header is True


@responses.activate
def test_successful_get_request(client):
    responses.add(
        responses.GET,
        f"{BASE_URL}/test",
        json={"status": "success"},
        status=200
    )

    result = client.get("/test")

    assert result == {"status": "success"}
    assert len(responses.calls) == 1


@pytest.mark.parametrize("status_code", [401, 403, 404])
@responses.activate
def test_http_error_handling(client, status_code):
    responses.add(
        responses.GET,
        f"{BASE_URL}/test",
        json={"error": "Request failed"},
        status=status_code
    )

    with pytest.raises(requests.exceptions.HTTPError) as error:
        client.get("/test")

    assert error.value.response.status_code == status_code


@responses.activate
def test_get_media_metadata(client):
    expected = {
        "id": MEDIA_ID,
        "name": "Test Video"
    }

    responses.add(
        responses.GET,
        f"{BASE_URL}/v1/medias/{MEDIA_ID}.json",
        json=expected,
        status=200
    )

    assert client.get_media_metadata(MEDIA_ID) == expected


@responses.activate
def test_get_media_stats(client):
    expected = {
        "plays": 150,
        "loads": 200
    }

    responses.add(
        responses.GET,
        f"{BASE_URL}/v1/stats/medias/{MEDIA_ID}.json",
        json=expected,
        status=200
    )

    assert client.get_media_stats(MEDIA_ID) == expected


@responses.activate
def test_get_daily_stats(client):
    expected = [
        {"date": START_DATE, "plays": 25}
    ]

    responses.add(
        responses.GET,
        f"{BASE_URL}/modern/stats/medias/{MEDIA_ID}/by_date",
        json=expected,
        status=200,
        match=[
            responses.matchers.query_param_matcher({
                "start_date": START_DATE,
                "end_date": END_DATE
            })
        ]
    )

    result = client.get_daily_stats(
        MEDIA_ID,
        START_DATE,
        END_DATE
    )

    assert result == expected


@responses.activate
def test_get_events_page(client):
    expected = [
        {
            "event_key": "event-001",
            "media_id": MEDIA_ID,
            "visitor_key": VISITOR_KEY
        }
    ]

    responses.add(
        responses.GET,
        f"{BASE_URL}/modern/stats/events",
        json=expected,
        status=200,
        match=[
            responses.matchers.query_param_matcher({
                "media_id": MEDIA_ID,
                "start_date": START_DATE,
                "end_date": END_DATE,
                "page": "2",
                "per_page": "100"
            })
        ]
    )

    result = client.get_events_page(
        MEDIA_ID,
        START_DATE,
        END_DATE,
        page=2,
        per_page=100
    )

    assert result == expected


@responses.activate
def test_get_visitor(client):
    expected = {
        "visitor_key": VISITOR_KEY
    }

    responses.add(
        responses.GET,
        f"{BASE_URL}/modern/stats/visitors/{VISITOR_KEY}",
        json=expected,
        status=200
    )

    assert client.get_visitor(VISITOR_KEY) == expected


def test_request_timeout(client):
    with patch.object(client.session, "get") as mock_get:
        mock_get.return_value.json.return_value = {
            "status": "success"
        }

        client.get("/test")

        mock_get.assert_called_once_with(
            f"{BASE_URL}/test",
            params=None,
            timeout=30
        )


def test_close_connection(client):
    with patch.object(client.session, "close") as mock_close:
        client.close()
        mock_close.assert_called_once()
