# economic-indicators

Fetch economic time series data from FRED. Supports interest rates (DFF, DGS10), inflation (CPIAUCSL), unemployment (UNRATE), GDP, VIX (VIXCLS), and thousands more. Use when you need actual data values for an economic indicator. Do NOT use for finding what was released on a specific date — use economic-calendar for that.

## Usage

```bash
# Fetch recent Fed Funds Rate
python3 scripts/fetch_indicator.py DFF

# Fetch CPI with date range
python3 scripts/fetch_indicator.py CPIAUCSL --start 2024-01-01 --end 2024-12-31

# Pretty-printed with context
python3 scripts/fetch_indicator.py DGS10 --pretty

# Search for series by keyword
python3 scripts/fetch_indicator.py --search "consumer price index" --limit 5

# Pretty search results
python3 scripts/fetch_indicator.py --search "unemployment rate" --pretty
```

## Arguments

| Argument | Description |
|----------|-------------|
| `SERIES_ID` | FRED series ID (positional, required unless --search) |
| `--start DATE` | Start date YYYY-MM-DD (default: 6 months ago) |
| `--end DATE` | End date YYYY-MM-DD (default: today) |
| `--search QUERY` | Search FRED for series by keyword (mutually exclusive with SERIES_ID) |
| `--limit N` | Max results for search (default: 10) |
| `--pretty` | Human-readable formatted output |

## Common Series IDs

| Series ID | Description | Frequency |
|-----------|-------------|-----------|
| DFF | Federal Funds Effective Rate | Daily |
| DGS10 | 10-Year Treasury Constant Maturity Rate | Daily |
| DGS2 | 2-Year Treasury Constant Maturity Rate | Daily |
| T10Y2Y | 10-Year minus 2-Year Treasury Spread | Daily |
| CPIAUCSL | Consumer Price Index (All Urban Consumers) | Monthly |
| CPILFESL | Core CPI (Less Food and Energy) | Monthly |
| UNRATE | Unemployment Rate | Monthly |
| PAYEMS | Nonfarm Payrolls (Total) | Monthly |
| GDP | Gross Domestic Product (Nominal) | Quarterly |
| GDPC1 | Real Gross Domestic Product | Quarterly |
| VIXCLS | CBOE Volatility Index (VIX) | Daily |
| ICSA | Initial Jobless Claims | Weekly |

## Requirements

- `FRED_API_KEY` environment variable (get one at https://fred.stlouisfed.org/docs/api/api_key.html)

## metadata

```json
{"openclaw":{"requires":{"bins":["python3"],"env":["FRED_API_KEY"]},"emoji":"📉"}}
```
