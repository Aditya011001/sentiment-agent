# HK & Korea Stock Sentiment Price Prediction

Predicts the next hourly price move from social sentiment and price data.

## Status
| Part | Korea | Hong Kong |
|---|---|---|
| Hourly prices | Yes | Fetch tested for Tencent only |
| Social posts | Naver (3 stocks) | Not yet |
| News (Exa) | Yes | Not yet |
| Prediction and report | Yes | Not yet |

## Setup
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # add APIFY_TOKEN and EXA_API_KEY
python -m uvicorn app.main:app --reload
```

## Run order
1. `POST /social/naver/{code}` (uses Apify credit)
2. `POST /news/{code}` (uses Exa credit)
3. `POST /sentiment/{code}`
4. Build features:
   `python -c "from app.services.feature_service import build_features; [build_features(c) for c in ['033780','105560','017670']]"`
5. Evaluate:
   `python -c "from app.services.model_service import compare; compare()"`
6. Report:
   `python -c "from app.services.report_service import build_report; print(build_report())"`

API docs: http://127.0.0.1:8000/docs

## Data
- Apify actor: `hgservices/naver-stock-discussion-scraper`
- Stocks: KT&G (033780), KB Financial (105560), SK Telecom (017670)
- Posts from 15 December 2026 (Korea time). SK Telecom hit the 400-post cap.
- Sentiment model: `tabularisai/multilingual-sentiment-analysis`

## Method
- Each post is matched to the first hourly bar closing at or after it.
- Target: the next bar's return. Model: Ridge regression.
- Walk-forward testing: train only on earlier bars.
- Paper position is "Long" if the direction is Up and recent sentiment is above usual.

## Results (69 tests)
| Model | Mean absolute error | Direction accuracy |
|---|---|---|
| No change | 0.498% | n/a |
| Price only | 0.509% | 48% |
| With sentiment | 0.505% | 59% |

Neither model beats "no change". The direction result is too small a sample to count as evidence.

## Limitations
- One social source for Korea; the task asks for two.
- Fewer than 5 stocks per exchange.
- General-purpose sentiment model, which misreads some investor language.
- No follower counts from Naver; off-topic posts are not filtered.
- News is collected but not used by the model.
- The last Yahoo hourly bar may differ from the official close.
- Not financial advice.