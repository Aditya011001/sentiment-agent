from dotenv import load_dotenv
from fastapi import FastAPI

from app.middlewares.logger import log_requests
from app.routes.price_routes import router as price_router
from app.routes.social_routes import router as social_router
from app.routes.news_routes import router as news_router
from app.routes.sentiment_routes import router as sentiment_router


load_dotenv()  # same as require("dotenv").config()

app = FastAPI(title="Sentiment Agent")
app.middleware("http")(log_requests)
app.include_router(news_router, prefix="/news")
app.include_router(price_router, prefix="/prices")
app.include_router(social_router, prefix="/social")
app.include_router(sentiment_router, prefix="/sentiment")