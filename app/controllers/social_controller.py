from fastapi import HTTPException, Query

from app.services import social_service


def scrape(code: str, limit: int = Query(10, ge=1, le=200)):
    posts = social_service.scrape_naver(code, limit)
    if not posts:
        raise HTTPException(status_code=404, detail=f"No posts for {code}")
    return {"code": code, "count": len(posts), "posts": posts}