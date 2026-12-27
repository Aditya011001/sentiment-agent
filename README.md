# HK & Korea Stock Sentiment Price Prediction

Predicts the next hourly price move for 10 stocks using social sentiment and price data.

Visual report: `reports/final_report.html`

## Setup
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # add APIFY_TOKEN and EXA_API_KEY
python -m uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

## Run order
With the server running, use a second terminal for the commands.

1. Korea posts: `POST /social/naver/{code}` with `limit` 400 (uses Apify credit)
2. Hong Kong posts (uses Apify credit):
   `python -c "from dotenv import load_dotenv; load_dotenv(); from app.services.telegram_service import fetch_history as f; f()"`
3. News: `POST /news/{code}` with the company name (uses Exa credit)
4. Sentiment: `POST /sentiment/{code}` (the first run downloads the model)
5. Features:
   `python -c "from app.services.feature_service import build_features as b; [b(c) for c in ['033780','105560','017670','012330','005490','0700','9988','3690','1810','0005']]"`
6. Test: `python -c "from app.services.model_service import compare; compare()"`
7. Report: `python -c "from app.services.report_service import build_report; print(build_report())"`

A new run collects newer data, so results will differ. The date filters are set in the code to start at 15 December 2026.

## Data
| Exchange | Social source (Apify actor) | Stocks | Coverage |
|---|---|---|---|
| Korea | Naver discussion boards (`hgservices/naver-stock-discussion-scraper`) | 033780, 105560, 017670, 012330, 005490 | From 15 Dec. 017670, 012330 and 005490 were capped at 400 posts (012330 and 005490 start 21 Dec) |
| Hong Kong | Telegram channel StockIntelligenceNews (`fetch_cat/telegram-channel-posts-scraper`) | 0700, 9988, 3690, 1810, 0005 | 22 to 26 Dec |

- News: Exa
- Hourly prices: Yahoo Finance
- Sentiment model: `tabularisai/multilingual-sentiment-analysis`

## Structure
`app/routes` → `app/controllers` → `app/services`, with request logging in `app/middlewares`.

## Method
- Each post is matched to the first hourly bar closing at or after it (UTC).
- Model: Ridge regression predicting the next bar's return.
- Walk-forward testing: the model trains only on answers already known at prediction time.
- Direction: Up or Down if the predicted move exceeds 0.1%, otherwise Flat.
- Paper position: Long if Up and recent sentiment is more than 0.05 above that stock's usual level.
- Support and resistance: lowest low and highest high in the window.

## Results (131 tests)
| Model | Mean absolute error | Direction accuracy |
|---|---|---|
| No change | 0.499% | n/a |
| Price only | 0.511% | 48% |
| With sentiment | 0.533% | 48% |

Neither model beats "no change", and adding sentiment did not help.

## Report
Stocks are ranked by mentions, and columns sort on click. Buzz compares recent posting volume with the stock's average.

## Reproducing
`data/` is not committed, so run all the steps in order. Price bars cover the 14 days before the run, so a much later run will not overlap these post dates.

## Limitations
- One social source per exchange; the task asks for two.
- Hong Kong posts are mostly factual news that scores close to neutral, so sentiment carries little signal there.
- Capped stocks cover less than 10 days.
- General-purpose sentiment model. Ads and exact duplicates are removed, but other off-topic posts may remain.
- News appears in the report but is not a model input.
- No follower counts from Naver; Hong Kong follower figures are the channel's subscriber count.
- The last Yahoo hourly bar may differ from the official close.
- Not financial advice.