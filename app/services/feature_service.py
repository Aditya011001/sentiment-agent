import json
from pathlib import Path

import pandas as pd

from app.services.price_service import fetch_hourly_bars


def build_features(code: str) -> pd.DataFrame:
    prefix, suffix = ("hk", "HK") if len(code) == 4 else ("naver", "KS")
    bars = pd.DataFrame(fetch_hourly_bars(f"{code}.{suffix}", days=14))
    posts = pd.DataFrame(json.loads(
        Path(f"data/scored/{prefix}_{code}.json").read_text(encoding="utf-8")))    
    for df in (bars, posts):
        df["time_utc"] = pd.to_datetime(df["time_utc"], utc=True).astype("datetime64[ns, UTC]")

    joined = pd.merge_asof(
        posts.sort_values("time_utc"),
        bars[["time_utc"]].rename(columns={"time_utc": "bar_time"}),
        left_on="time_utc", right_on="bar_time", direction="forward")
    hourly = joined.groupby("bar_time").agg(
        n_posts=("sentiment", "size"), sentiment=("sentiment", "mean"))

    table = bars.join(hourly, on="time_utc")
    table[["n_posts", "sentiment"]] = table[["n_posts", "sentiment"]].fillna(0)
    table["next_return"] = table["close"].shift(-1) / table["close"] - 1  # the target
    table["target_time"] = table["time_utc"].shift(-1)
    table = table[table["time_utc"] >= posts["time_utc"].min()]

    Path("data/features").mkdir(parents=True, exist_ok=True)
    table.to_csv(f"data/features/{code}.csv", index=False)
    return table