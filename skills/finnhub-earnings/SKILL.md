---
description: "Fetch earnings surprises (actual vs estimated EPS) and earnings calendar dates from Finnhub. Use when users ask about earnings beats/misses, EPS surprises, upcoming earnings dates, or historical earnings results."
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":["FINNHUB_API_KEY"]},"emoji":"📅"}}
---

# finnhub-earnings

Fetch earnings surprises and earnings calendar data from Finnhub.

## Usage

```bash
# All earnings data (surprises + calendar)
python3 scripts/fetch_earnings.py AAPL

# Only earnings surprises (last 4 quarters)
python3 scripts/fetch_earnings.py TSLA --section surprises

# More quarters of surprise data
python3 scripts/fetch_earnings.py MSFT --section surprises --limit 8

# Only earnings calendar
python3 scripts/fetch_earnings.py NVDA --section calendar

# Pretty output
python3 scripts/fetch_earnings.py AAPL --pretty
```

## Arguments

| Argument | Description |
|---|---|
| `SYMBOL` | Stock ticker symbol (required) |
| `--section` | Data to fetch: surprises, calendar, all (default: all) |
| `--limit` | Number of quarters for surprises (default: 4) |
| `--pretty` | Human-readable formatted output |

## Environment Variables

- `FINNHUB_API_KEY` - Required. Get one at https://finnhub.io/register
