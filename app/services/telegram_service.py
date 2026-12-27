import json
import os
from pathlib import Path

from apify_client import ApifyClient

ACTOR_ID = "fetch_cat/telegram-channel-posts-scraper"


def search_company(code: str, name: str, channel: str = "StockIntelligenceNews",
                   limit: int = 100) -> list[dict]:
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR_ID).call(run_input={
        "channels": [channel],
        "searchQuery": name,
        "sinceDate": "2026-12-15",
        "maxPosts": limit,
        "maxPagesPerChannel": 30,
        "includeMedia": False,
        "includeCommentCount": False,
    })
    posts = [
        {"time_utc": i["date"], "text": i["text"], "views": i["views"],
         "likes": i.get("reactionCount"), "followers": i.get("subscriberCount"),
         "url": i["postUrl"]}
        for i in client.dataset(run.default_dataset_id).iterate_items()
    ]
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    Path(f"data/raw/hk_{code}.json").write_text(
        json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")
    return posts


COMPANIES = {
    "0700": ["騰訊", "腾讯"],
    "9988": ["阿里巴巴"],
    "3690": ["美團", "美团"],
    "1810": ["小米"],
    "0005": ["匯豐", "滙豐", "汇丰"],
}


def fetch_history(channel: str = "StockIntelligenceNews"):
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR_ID).call(run_input={
        "channels": [channel],
        "keywords": [n for names in COMPANIES.values() for n in names],
        "sinceDate": "2026-12-15",
        "maxPosts": 1500,
        "maxPagesPerChannel": 500,
        "runTimeSecs": 285,
        "includeMedia": False,
        "includeCommentCount": False,
    })
    items = list(client.dataset(run.default_dataset_id).iterate_items())
    for code, names in COMPANIES.items():
        posts = [
            {"time_utc": i["date"], "text": i["text"], "views": i["views"],
             "likes": i.get("reactionCount"), "followers": i.get("subscriberCount"),
             "url": i["postUrl"]}
            for i in items if any(n in i["text"] for n in names)
        ]
        Path(f"data/raw/hk_{code}.json").write_text(
            json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")
        oldest = min((p["time_utc"] for p in posts), default=None)
        print(code, len(posts), oldest)
    summary = client.key_value_store(run.default_key_value_store_id).get_record("RUN_SUMMARY")
    print(summary["value"]["channels"])