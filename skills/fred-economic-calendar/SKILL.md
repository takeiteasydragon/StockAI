# economic-calendar

Look up what economic data releases (CPI, jobs report, FOMC decisions, GDP, etc.) occurred on a specific date, or find upcoming release dates for a given economic series. Use when investigating whether a macro event coincided with a stock price movement. Do NOT use for fetching actual economic data values — use economic-indicators for that.

## Usage

```bash
# What economic data was released on a specific date?
python3 scripts/fetch_calendar.py --date 2024-12-06

# When was CPI data recently released?
python3 scripts/fetch_calendar.py --series CPIAUCSL

# Pretty-printed output
python3 scripts/fetch_calendar.py --date 2024-12-06 --pretty
python3 scripts/fetch_calendar.py --series CPIAUCSL --pretty
```

## Arguments

| Argument | Description |
|----------|-------------|
| `--date DATE` | Date to check for releases (YYYY-MM-DD) |
| `--series SERIES_ID` | Find recent release dates for a specific series (e.g., CPIAUCSL) |
| `--pretty` | Human-readable formatted output |

One of `--date` or `--series` is required.

## Requirements

- `FRED_API_KEY` environment variable (get one at https://fred.stlouisfed.org/docs/api/api_key.html)

## metadata

```json
{"openclaw":{"requires":{"bins":["python3"],"env":["FRED_API_KEY"]},"emoji":"📅"}}
```
