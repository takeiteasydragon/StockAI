---
description: "Fetch recent news articles about a specific company or general market news from Finnhub. Use when users ask about news, headlines, press coverage, or recent events for a stock or the overall market."
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":["FINNHUB_API_KEY"]},"emoji":"📰"}}
---

# finnhub-news

Fetch company-specific or general market news from Finnhub.

## Usage

```bash
# Company news (last 7 days)
python3 scripts/fetch_news.py AAPL

# Company news with date range
python3 scripts/fetch_news.py TSLA --from 2025-01-01 --to 2025-01-31

# General market news
python3 scripts/fetch_news.py --market

# Market news by category
python3 scripts/fetch_news.py --market --category crypto

# Pretty output with limit
python3 scripts/fetch_news.py AAPL --limit 5 --pretty
```

## Arguments

| Argument | Description |
|---|---|
| `SYMBOL` | Stock ticker symbol (required unless `--market`) |
| `--market` | Fetch general market news instead of company news |
| `--category` | Market news category: general, forex, crypto, merger (default: general) |
| `--from` | Start date YYYY-MM-DD (default: 7 days ago) |
| `--to` | End date YYYY-MM-DD (default: today) |
| `--limit` | Max number of articles (default: 10) |
| `--pretty` | Human-readable formatted output |

## Environment Variables

- `FINNHUB_API_KEY` - Required. Get one at https://finnhub.io/register
