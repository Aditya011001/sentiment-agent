from fastapi import HTTPException

from app.services import news_service


def get_news(code: str, name: str):
    news = news_service.fetch_news(code, name)
    if not news:
        raise HTTPException(status_code=404, detail=f"No news for {name}")
    return {"code": code, "count": len(news), "news": news}