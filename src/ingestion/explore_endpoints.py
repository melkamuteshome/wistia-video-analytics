
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.environ["WISTIA_API_TOKEN"]
MEDIA_IDS = os.environ["WISTIA_MEDIA_IDS"].split(",")

BASE_URL = "https://api.wistia.com"

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Accept": "application/json",
    "X-Wistia-API-Version": "2026-03"
}


def show_schema(data, depth=0):
    indent = "  " * depth

    if depth > 3:
        return

    if isinstance(data, dict):
        for key, value in data.items():
            print(f"{indent}{key}: {type(value).__name__}")

            if isinstance(value, (dict, list)):
                show_schema(value, depth + 1)

    elif isinstance(data, list):
        print(f"{indent}Records returned: {len(data)}")

        if data:
            show_schema(data[0], depth + 1)


def test_endpoint(name, path, params=None):

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    try:
        response = requests.get(
            BASE_URL + path,
            headers=headers,
            params=params,
            timeout=30
        )

        print("Status Code:", response.status_code)

        if response.status_code == 200:
            print("Connection successful!")
            show_schema(response.json())
        else:
            print("Request unsuccessful.")

    except requests.RequestException as error:
        print("Request error:", error)


for media_id in MEDIA_IDS:

    media_id = media_id.strip()

    # Media metadata
    test_endpoint(
        f"MEDIA METADATA: {media_id}",
        f"/v1/medias/{media_id}.json"
    )

    # Viewing events
    test_endpoint(
        f"VIEWING EVENTS: {media_id}",
        "/modern/stats/events",
        {
            "media_id": media_id,
            "page": 1,
            "per_page": 2
        }
    )


# Visitor schema exploration
test_endpoint(
    "VISITOR INFORMATION",
    "/modern/stats/visitors",
    {
        "page": 1,
        "per_page": 2
    }
)
