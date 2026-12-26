import json
from html import escape
from pathlib import Path

from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.services.model_service import load_data

NAMES = {"033780": "KT&G", "105560": "KB Financial", "017670": "SK Telecom"}
COLUMNS = ["ret", "sentiment", "log_posts"]


def weighted(df):
    return (df["sentiment"] * df["n_posts"]).sum() / max(df["n_posts"].sum(), 1)


def build_report() -> str:
    data = load_data()
    model = make_pipeline(StandardScaler(), Ridge(alpha=10))
    model.fit(data[COLUMNS], data["next_return"])
    rows = []
    for code, name in NAMES.items():
        import numpy as np
        import pandas as pd
        df = pd.read_csv(f"data/features/{code}.csv")
        df["ret"] = df["close"].pct_change()
        df["log_posts"] = np.log1p(df["n_posts"])
        last = df.iloc[-1]
        predicted = model.predict(df[COLUMNS].tail(1))[0]
        recent, usual = weighted(df.tail(7)), weighted(df)
        posts = json.loads(Path(f"data/scored/naver_{code}.json").read_text(encoding="utf-8"))
        direction = "Up" if predicted > 0.001 else "Down" if predicted < -0.001 else "Flat"
        long = direction == "Up" and recent > usual
        news_file = Path(f"data/raw/news_{code}.json")
        news = json.loads(news_file.read_text(encoding="utf-8")) if news_file.exists() else []
        latest = max(news, key=lambda n: n["published"] or "", default=None)
        headline = escape(latest["title"]) if latest else "none"
        rows.append({
            "Ticker": code, "Name": name, "Price": f"{last['close']:,.0f}",
            "As of (UTC)": last["time_utc"][:16], "Posts": len(posts),
            "Sentiment": round(recent, 2), "Usual": round(usual, 2),
            "Direction": direction, "Position (paper)": "Long" if long else "None",
            "Support": f"{df['low'].min():,.0f}",
            "Resistance": f"{df['high'].max():,.0f}",
            "Next price": f"{last['close'] * (1 + predicted):,.0f}",
            "Latest news": headline,
        })

    rows.sort(key=lambda r: r["Posts"], reverse=True)
    head = "".join(f"<th>{k}</th>" for k in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in r.values()) + "</tr>" for r in rows)
    top = rows[0]["Posts"]
    bars = "".join(
        f"<p>{r['Name']}<span style='display:block;height:14px;background:#47a;"
        f"width:{r['Posts'] / top * 100:.0f}%'></span>{r['Posts']} posts</p>" for r in rows)
    html = (
        "<!doctype html><meta charset='utf-8'><title>Sentiment report</title>"
        "<style>body{font-family:sans-serif;margin:24px}td,th{border:1px solid #ccc;padding:6px}"
        "table{border-collapse:collapse}</style>"
        f"<h1>Korea (KRX)</h1><table><tr>{head}</tr>{body}</table><h2>Mentions</h2>{bars}"
        "<p>Limits: post counts may be capped (SK Telecom hit 400). General-purpose sentiment "
        "model. The prediction has not beaten a no-change baseline. Not financial advice.</p>")
    Path("reports").mkdir(exist_ok=True)
    Path("reports/report.html").write_text(html, encoding="utf-8")
    return "reports/report.html"