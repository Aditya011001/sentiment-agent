from fastapi import APIRouter

from app.controllers import price_controller

router = APIRouter()
router.get("/{ticker}")(price_controller.get_prices)