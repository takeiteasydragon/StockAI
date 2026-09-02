---
description: "Fetch recent news articles about a specific stock from Yahoo Finance via yfinance. Use as a complementary news source alongside Finnhub — Yahoo Finance aggregates from 15+ publishers (Barron's, IBD, Zacks, Simply Wall St, 24/7 Wall St, etc.) and often has better coverage for mid/small-cap stocks."
metadata: {"openclaw":{"requires":{"bins":["python3"],"pip":["yfinance"]},"emoji":"📰"}}
---

# yf-news

Fetch company news from Yahoo Finance via yfinance. Complements finnhub-news by aggregating from different publisher sources. No API key required.

## Usage

```bash
# Default: latest 10 news articles for a ticker
python3 scripts/fetch_news.py RKLB

# Limit results
python3 scripts/fetch_news.py TSLA --limit 5

# Pretty output (human-readable)
python3 scripts/fetch_news.py NVDA --limit 5 --pretty

# Raw output (machine-readable, for Agent consumption)
python3 scripts/fetch_news.py AAPL --limit 10
```

## Arguments

| Argument | Description |
|---|---|
| `SYMBOL` | Stock ticker symbol (required) |
| `--limit` | Max number of articles (default: 10) |
| `--pretty` | Human-readable formatted output |

## Notes

- No API key needed (uses Yahoo Finance public data via yfinance)
- Best for individual stock news; does not support market-wide news (use finnhub-news `--market` for that)
- Sources include: Barron's, Investor's Business Daily, Zacks, Simply Wall St, 24/7 Wall St, StockStory, Insider Monkey, Motley Fool, and more
- Returns title, publisher, publish date, summary, and URL for each article
