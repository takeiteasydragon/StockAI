---
name: sec-filings
description: "Fetch SEC EDGAR filings including 8-K material events, 10-K annual reports, and 10-Q quarterly reports. Use when users ask about SEC filings, material events (acquisitions, executive changes, layoffs, restructuring), or regulatory disclosures. Do NOT use for insider trading (use insider-holdings) or financial statements (use financials)."
tools: Bash, Read
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":["EDGAR_IDENTITY"]},"emoji":"🏛️"}}
---

# SEC EDGAR Filings Skill

Fetch SEC EDGAR filings (8-K, 10-K, 10-Q) for a stock ticker using the edgartools library.

## Setup

1. **EDGAR_IDENTITY** is your email address. The SEC requires a valid User-Agent string for EDGAR API access.
2. Set the environment variable:
   ```bash
   export EDGAR_IDENTITY="your.name@example.com"
   ```
   Or add to your `.env` file:
   ```
   EDGAR_IDENTITY=your.name@example.com
   ```
3. Install the library:
   ```bash
   pip install edgartools
   ```

## Usage

```bash
python3 {baseDir}/scripts/fetch_filings.py SYMBOL [--form FORM] [--section SECTION] [--count N] [--date DATE] [--query QUERY] [--pretty]
```

### Arguments

- `SYMBOL` (required): Stock ticker symbol (e.g., TSLA, AAPL, MSFT)
- `--form`: Filing form type. Valid values: `8-K`, `10-K`, `10-Q`, `all`. Default: `8-K`
- `--section`: Output mode. Valid values: `list`, `detail`, `search`. Default: `list`
  - **list**: Filing metadata table (date, form, description, accession number)
  - **detail**: Content of the latest filing. For 8-K: extract items with first 2000 chars per item. For 10-K/10-Q: metadata + section headers
  - **search**: Full-text search across filings (requires `--query`)
- `--count`: Number of filings to show in list mode. Default: 10
- `--date`: Filter by date. Format: `YYYY-MM-DD` (on or after) or `YYYY-MM-DD:YYYY-MM-DD` (range)
- `--query`: Search term for `--section search`
- `--pretty`: Human-readable formatted output

### Examples

```bash
# List recent 8-K filings for TSLA
python3 {baseDir}/scripts/fetch_filings.py TSLA

# List 10-K annual reports for AAPL
python3 {baseDir}/scripts/fetch_filings.py AAPL --form 10-K

# Get detail of latest 8-K filing
python3 {baseDir}/scripts/fetch_filings.py TSLA --section detail

# List filings after a specific date
python3 {baseDir}/scripts/fetch_filings.py MSFT --date 2024-01-01

# List filings within a date range
python3 {baseDir}/scripts/fetch_filings.py MSFT --date 2024-01-01:2024-06-30

# Search filings for a keyword
python3 {baseDir}/scripts/fetch_filings.py AAPL --section search --query "restructuring"

# List all form types
python3 {baseDir}/scripts/fetch_filings.py TSLA --form all --count 20 --pretty
```
