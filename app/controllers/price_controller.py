from fastapi import HTTPException

from app.services import price_service


def get_prices(ticker: str):
    bars = price_service.fetch_hourly_bars(ticker)
    if not bars:
        raise HTTPException(status_code=404, detail=f"No price data for {ticker}")
    return {"ticker": ticker, "count": len(bars), "bars": bars}