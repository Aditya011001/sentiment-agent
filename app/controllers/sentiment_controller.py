from fastapi import HTTPException

from app.services import sentiment_service


def score(code: str):
    posts = sentiment_service.score_posts(code)
    if not posts:
        raise HTTPException(status_code=404, detail=f"No saved posts for {code}")
    average = sum(p["sentiment"] for p in posts) / len(posts)
    return {"code": code, "count": len(posts), "average": round(average, 3),
            "sample": posts[:5]}