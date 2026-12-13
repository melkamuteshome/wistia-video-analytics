
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.environ["WISTIA_API_TOKEN"]
MEDIA_IDS = os.environ["WISTIA_MEDIA_IDS"].split(",")

BASE_URL = "https://api.wistia.com/v1/stats/medias"

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Accept": "application/json"
}


def explore_structure(data, depth=0):
    indent = "  " * depth

    if depth > 4:
        return

    if isinstance(data, dict):
        for key, value in data.items():
            print(f"{indent}{key}: {type(value).__name__}")

            if isinstance(value, (dict, list)):
                explore_structure(value, depth + 1)

    elif isinstance(data, list):
        print(f"{indent}Number of elements: {len(data)}")

        if data:
            explore_structure(data[0], depth + 1)


for media_id in MEDIA_IDS:

    media_id = media_id.strip()

    print("\n" + "=" * 60)
    print(f"MEDIA ID: {media_id}")
    print("=" * 60)

    url = f"{BASE_URL}/{media_id}.json"

    response = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    print("\nMEDIA PERFORMANCE METRICS")

    for field in [
        "load_count",
        "play_count",
        "play_rate",
        "hours_watched"
    ]:
        print(f"{field}: {data.get(field)}")

    print("\nENGAGEMENT STRUCTURE")
    explore_structure(data.get("engagement"))

    print("\nVISITOR STRUCTURE")
    explore_structure(data.get("visitors"))

    print("\nCOMPLETE RESPONSE SCHEMA")
    explore_structure(data)
