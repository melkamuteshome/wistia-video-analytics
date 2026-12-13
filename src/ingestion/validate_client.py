
import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from wistia_client import WistiaClient

load_dotenv()

client = WistiaClient(
    os.environ["WISTIA_API_TOKEN"]
)

media_ids = os.environ["WISTIA_MEDIA_IDS"].split(",")

today = datetime.now(timezone.utc).date()

start_date = (today - timedelta(days=30)).isoformat()
end_date = (today - timedelta(days=1)).isoformat()

try:

    for media_id in media_ids:

        media_id = media_id.strip()

        print("\n" + "=" * 50)
        print("MEDIA:", media_id)
        print("=" * 50)

        metadata = client.get_media_metadata(media_id)
        print("Metadata: SUCCESS")

        stats = client.get_media_stats(media_id)
        print("Media statistics: SUCCESS")

        daily = client.get_daily_stats(
            media_id, start_date, end_date
        )

        print("Daily statistics: SUCCESS")
        print("Daily response type:", type(daily).__name__)

        if isinstance(daily, list):
            print("Daily records:", len(daily))

            if daily:
                print("Daily fields:", list(daily[0].keys()))

        elif isinstance(daily, dict):
            print("Daily fields:", list(daily.keys()))

        page1 = client.get_events_page(
            media_id,
            start_date,
            end_date,
            page=1,
            per_page=2
        )

        page2 = client.get_events_page(
            media_id,
            start_date,
            end_date,
            page=2,
            per_page=2
        )

        print("Page 1 records:", len(page1))
        print("Page 2 records:", len(page2))

        keys1 = {e["event_key"] for e in page1}
        keys2 = {e["event_key"] for e in page2}

        print("Duplicate events across pages:",
              len(keys1.intersection(keys2)))

        all_events = page1 + page2

        print("Media filter valid:", all(
            e.get("media_id") == media_id
            for e in all_events
        ) if all_events else "No events to validate")

        if all_events:
            dates = [
                e["received_at"]
                for e in all_events
            ]

            print("Earliest sample event:", min(dates))
            print("Latest sample event:", max(dates))

            visitor_key = all_events[0].get("visitor_key")

            if visitor_key:
                visitor = client.get_visitor(visitor_key)
                print("Visitor lookup: SUCCESS")
                print("Visitor fields:", list(visitor.keys()))

finally:
    client.close()
