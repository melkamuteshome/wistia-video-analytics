
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_TOKEN = os.getenv("WISTIA_API_TOKEN")
MEDIA_IDS = os.getenv("WISTIA_MEDIA_IDS", "").split(",")

# Reject missing credentials and example placeholder values.
if not API_TOKEN or API_TOKEN == "YOUR_AUTHORIZED_API_TOKEN":  # nosec B105
    raise ValueError("Configure your auth" \
    "orized API token in .env")

BASE_URL = "https://api.wistia.com/v1/stats/medias"

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Accept": "application/json"
}

# Test both media IDs
for media_id in MEDIA_IDS:
    media_id = media_id.strip()

    if not media_id:
        continue

    url = f"{BASE_URL}/{media_id}.json"

    print(f"\nTesting Media ID: {media_id}")

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=30
        )

        print("Status Code:", response.status_code)

        if response.status_code == 200:
            data = response.json()
            print("Connection successful!")

            if isinstance(data, dict):
                print("Available fields:", list(data.keys()))
            else:
                print("Response type:", type(data).__name__)

        elif response.status_code == 401:
            print("Authentication failed.")

        elif response.status_code == 403:
            print("Insufficient API permissions.")

        elif response.status_code == 404:
            print("Media or endpoint not found.")

        elif response.status_code == 429:
            print("API rate limit exceeded.")

        else:
            print("API request failed.")

    except requests.RequestException as error:
        print("Connection error:", error)
