
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class WistiaClient:

    BASE_URL = "https://api.wistia.com"

    def __init__(self, api_token):

        if not api_token:
            raise ValueError("API token is required")

        self.session = requests.Session()

        self.session.headers.update({
            "Authorization": f"Bearer {api_token}",
            "Accept": "application/json",
            "X-Wistia-API-Version": "2026-03"
        })

        retry_strategy = Retry(
            total=5,
            backoff_factor=1,
            status_forcelist=[
                429, 500, 502, 503, 504
            ],
            allowed_methods=["GET"],
            respect_retry_after_header=True
        )

        adapter = HTTPAdapter(
            max_retries=retry_strategy
        )

        self.session.mount("https://", adapter)

    def get(self, endpoint, params=None):

        response = self.session.get(
            self.BASE_URL + endpoint,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    def get_media_metadata(self, media_id):

        return self.get(
            f"/v1/medias/{media_id}.json"
        )

    def get_media_stats(self, media_id):

        return self.get(
            f"/v1/stats/medias/{media_id}.json"
        )

    def get_daily_stats(
        self, media_id, start_date, end_date
    ):

        return self.get(
            f"/modern/stats/medias/{media_id}/by_date",
            params={
                "start_date": start_date,
                "end_date": end_date
            }
        )

    def get_events_page(
        self,
        media_id,
        start_date,
        end_date,
        page=1,
        per_page=100
    ):

        return self.get(
            "/modern/stats/events",
            params={
                "media_id": media_id,
                "start_date": start_date,
                "end_date": end_date,
                "page": page,
                "per_page": per_page
            }
        )

    def get_visitor(self, visitor_key):

        return self.get(
            f"/modern/stats/visitors/{visitor_key}"
        )

    def close(self):
        self.session.close()
