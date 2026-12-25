from fastapi import HTTPException, Query

from app.services import social_service

def scrape(
    code: str,
    limit: int = Query(10, ge=1, le=500),
    date_from: str = "2026-12-15",
):
    posts = social_service.scrape_naver(code, limit, date_from)
    if not posts:
        raise HTTPException(status_code=404, detail=f"No posts for {code}")
    return {"code": code, "count": len(posts), "posts": posts}