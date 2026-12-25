from fastapi import APIRouter

from app.controllers import sentiment_controller

router = APIRouter()
router.post("/{code}")(sentiment_controller.score)