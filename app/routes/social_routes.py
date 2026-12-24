from fastapi import APIRouter

from app.controllers import social_controller

router = APIRouter()
router.post("/naver/{code}")(social_controller.scrape)