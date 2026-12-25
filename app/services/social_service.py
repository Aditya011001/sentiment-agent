import json
import os
from datetime import datetime, timezone
from pathlib import Path

from apify_client import ApifyClient

ACTOR_ID = "hgservices/naver-stock-discussion-scraper"
RAW_DIR = Path("data/raw")


def to_post(item: dict) -> dict:
    written = datetime.fromisoformat(item["writtenAt"])
    return {
        "time_utc": written.astimezone(timezone.utc).isoformat(),
        "text": f"{item['title']}\n{item['text']}",
        "likes": item["likes"],
        "dislikes": item["dislikes"],
        "views": item["views"],
        "followers": None,  # Naver doesn't provide this
        "url": item["url"],
    }

def scrape_naver(code: str, limit: int = 10, date_from: str = "2026-12-15") -> list[dict]:
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR_ID).call(
        run_input={"stocks": [code], "maxResults": limit, "dateFrom": date_from}
    )
    items = client.dataset(run.default_dataset_id).iterate_items()
    posts = [to_post(item) for item in items]

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / f"naver_{code}.json"
    path.write_text(json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")
    return posts