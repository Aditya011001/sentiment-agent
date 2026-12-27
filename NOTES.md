# Source attempts

## Naver (used)
- hgservices/naver-stock-discussion-scraper. Busy boards are costly:
  10 Samsung posts spanned about 18 minutes, so quieter large caps were chosen.

## Telegram (used)
- fetch_cat/telegram-channel-posts-scraper on StockIntelligenceNews.
- Keyword search for Tencent returned 22 posts, all from 26 Dec.
- Filtering channel history read 8,400 posts and saved 281 matches back to
  22 Dec, then stopped at the run time limit.

## LIHKG (not used)
- claude_code_reviewer/lihkg-scraper-en: search returned 0 rows
  ("沒有相關文章"); category listing also returned nothing.
- thescrapelab/lihkg-posts-replies: HTTP 403 on /category/15.

## Moomoo (not used)
- DNS lookup failed on my network; Google DNS resolved it. Not scraped.

# Fix made during testing
- The first walk-forward version could train on a next-bar answer that was not
  yet known when mixing Korea and Hong Kong. It now filters on target_time.
- A repeated bot advertisement and duplicate posts inflated Tencent's count
  (229 before filtering, 82 after). Scoring now removes them.