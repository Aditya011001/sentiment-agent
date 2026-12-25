from fastapi import APIRouter

from app.controllers import news_controller

router = APIRouter()
router.post("/{code}")(news_controller.get_news)