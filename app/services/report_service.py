import json
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.services.model_service import load_data

MARKETS = {
    "Korea (KRX)": {"033780": "KT&G", "105560": "KB Financial", "017670": "SK Telecom",
                    "012330": "Hyundai Mobis", "005490": "POSCO Holdings"},
    "Hong Kong (HKEX)": {"0700": "Tencent", "9988": "Alibaba", "3690": "Meituan",
                         "1810": "Xiaomi", "0005": "HSBC"},
}
COLUMNS = ["ret", "sentiment", "log_posts"]

SORT_SCRIPT = """<script>
document.querySelectorAll('th').forEach(th => th.onclick = () => {
  const table = th.closest('table'), i = th.cellIndex;
  const rows = [...table.rows].slice(1);
  const value = row => row.cells[i].textContent;
  th.asc = !th.asc;
  rows.sort((a, b) => {
    const x = Number(value(a).replace(/,|x$/g, ''));
    const y = Number(value(b).replace(/,|x$/g, ''));
    const diff = isNaN(x) || isNaN(y) ? value(a).localeCompare(value(b)) : x - y;
    return th.asc ? diff : -diff;
  });
  rows.forEach(r => r.parentNode.appendChild(r));
});
</script>"""


def weighted(df):
    return (df["sentiment"] * df["n_posts"]).sum() / max(df["n_posts"].sum(), 1)


def build_row(code: str, name: str, model) -> dict:
    prefix, fmt = ("hk", ",.2f") if len(code) == 4 else ("naver", ",.0f")
    df = pd.read_csv(f"data/features/{code}.csv")
    df["ret"] = df["close"].pct_change()
    df["log_posts"] = np.log1p(df["n_posts"])
    last = df.iloc[-1]
    predicted = model.predict(df[COLUMNS].tail(1))[0]
    recent, usual = weighted(df.tail(7)), weighted(df)
    buzz = df["n_posts"].tail(7).mean() / max(df["n_posts"].mean(), 0.01)
    posts = json.loads(Path(f"data/scored/{prefix}_{code}.json").read_text(encoding="utf-8"))
    direction = "Up" if predicted > 0.001 else "Down" if predicted < -0.001 else "Flat"
    long = direction == "Up" and recent - usual > 0.05
    news_file = Path(f"data/raw/news_{code}.json")
    news = json.loads(news_file.read_text(encoding="utf-8")) if news_file.exists() else []
    latest = max(news, key=lambda n: n["published"] or "", default=None)
    return {
        "Ticker": code, "Name": name, "Price": format(last["close"], fmt),
        "As of (UTC)": last["time_utc"][:16], "Posts": len(posts),
        "Buzz": f"{buzz:.1f}x",
        "Sentiment": round(recent, 2), "Usual": round(usual, 2),
        "Direction": direction, "Position (paper)": "Long" if long else "None",
        "Support": format(df["low"].min(), fmt),
        "Resistance": format(df["high"].max(), fmt),
        "Next price": format(last["close"] * (1 + predicted), fmt),
        "Latest news": escape(latest["title"]) if latest else "none",
    }


def build_section(market: str, rows: list[dict]) -> str:
    rows.sort(key=lambda r: r["Posts"], reverse=True)
    head = "".join(f"<th style='cursor:pointer'>{k}</th>" for k in rows[0])
    body = "".join(
        "<tr>" + "".join(f"<td>{v}</td>" for v in r.values()) + "</tr>" for r in rows)
    top = max(rows[0]["Posts"], 1)
    bars = "".join(
        f"<p>{r['Name']}<span style='display:block;height:14px;background:#47a;"
        f"width:{r['Posts'] / top * 100:.0f}%'></span>{r['Posts']} posts</p>" for r in rows)
    return f"<h1>{market}</h1><table><tr>{head}</tr>{body}</table><h2>Mentions</h2>{bars}"


def build_report() -> str:
    data = load_data()
    model = make_pipeline(StandardScaler(), Ridge(alpha=10))
    model.fit(data[COLUMNS], data["next_return"])
    sections = "".join(
        build_section(market, [build_row(c, n, model) for c, n in names.items()])
        for market, names in MARKETS.items())
    html = (
        "<!doctype html><meta charset='utf-8'><title>Sentiment report</title>"
        "<style>body{font-family:sans-serif;margin:24px}td,th{border:1px solid #ccc;padding:6px}"
        "table{border-collapse:collapse}</style>"
        f"{sections}"
        "<p>Click a column header to sort. Buzz compares recent posts per bar with the "
        "stock's average. Limits: Hong Kong posts cover only 22 to 26 December and come "
        "from a news channel. SK Telecom, Hyundai Mobis and POSCO posts were capped at 400. "
        "The prediction has not beaten a no-change baseline. Not financial advice.</p>"
        f"{SORT_SCRIPT}")
    Path("reports").mkdir(exist_ok=True)
    Path("reports/report.html").write_text(html, encoding="utf-8")
    return "reports/report.html"