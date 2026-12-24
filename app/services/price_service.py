from datetime import datetime, timedelta, timezone

import yfinance as yf


def fetch_hourly_bars(ticker: str, days: int = 10) -> list[dict]:
    df = yf.Ticker(ticker).history(period="1mo", interval="1h")
    if df.empty:
        return []

    now = datetime.now(timezone.utc)
    start = now - timedelta(days=days)
    bars = []
    for opened_at, row in df.iterrows():
        # Yahoo labels a bar by its OPEN time; shift to the close to avoid peeking
        closed_at = opened_at.tz_convert("UTC") + timedelta(hours=1)
        if start <= closed_at <= now:
            bars.append({
                "time_utc": closed_at.isoformat(),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": int(row["Volume"]),
            })
    return bars