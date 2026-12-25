import json
import os
from pathlib import Path

from exa_py import Exa

RAW_DIR = Path("data/raw")


def fetch_news(code: str, name: str, date_from: str = "2026-12-15") -> list[dict]:
    exa = Exa(api_key=os.environ["EXA_API_KEY"])
    result = exa.search(
        f"{name} stock news",
        category="news",
        num_results=10,
        start_published_date=date_from,
        contents={"highlights": True},
    )
    news = [
        {
            "published": r.published_date,
            "title": r.title,
            "text": " ".join(r.highlights or []),
            "url": r.url,
        }
        for r in result.results
    ]
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / f"news_{code}.json"
    path.write_text(json.dumps(news, ensure_ascii=False, indent=2), encoding="utf-8")
    return news