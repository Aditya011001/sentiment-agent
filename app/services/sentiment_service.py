import json
from functools import lru_cache
from pathlib import Path

from transformers import pipeline

WEIGHTS = {"very negative": -1, "negative": -0.5, "neutral": 0,
           "positive": 0.5, "very positive": 1}


@lru_cache  # load the model only once
def get_model():
    return pipeline("text-classification",
                    model="tabularisai/multilingual-sentiment-analysis")


def score_posts(code: str) -> list[dict]:
    prefix = "hk" if len(code) == 4 else "naver"  
    path = Path(f"data/raw/{prefix}_{code}.json")
    if not path.exists():
        return []
    posts = json.loads(path.read_text(encoding="utf-8"))
    seen, clean = set(), []
    for p in posts:
        is_ad = "私人投資顧問" in p["text"][:60]
        if not is_ad and p["text"] not in seen:
            seen.add(p["text"])
            clean.append(p)
    posts = clean
    results = get_model()([p["text"] for p in posts], top_k=None, truncation=True)
    for post, probs in zip(posts, results):
        score = sum(WEIGHTS[r["label"].lower()] * r["score"] for r in probs)
        post["sentiment"] = round(score, 3)  # -1 to +1

    out = Path(f"data/scored/{prefix}_{code}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")
    return posts