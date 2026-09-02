---
name: yf-company-profile
description: "Fetch company overview, financial metrics, risk indicators, and growth data. Use when users ask about what a company does, its sector, industry, market cap, valuation ratios, profitability, short interest, cash position, debt levels, governance risk scores, or business summary for a given ticker symbol."
tools: Bash, Read
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":[]},"emoji":"🏢"}}
---

# Company Profile Skill

Fetch company overview, sector/industry classification, and key financial metrics for a stock ticker.

## Usage

```bash
python3 {baseDir}/scripts/fetch_profile.py SYMBOL [--section SECTION]
```

### Arguments

- `SYMBOL` (required): Stock ticker symbol (e.g., TSLA, AAPL, MSFT)
- `--section`: Which data section to return. Valid values: `overview`, `valuation`, `profitability`, `risk`, `growth`, `all`. Default: `all`

### Output Sections

- **OVERVIEW**: Company name, sector, industry, country, employees, website, business summary
- **VALUATION**: Market cap, P/E, P/B, P/S, EV/EBITDA, 52-week range, beta
- **PROFITABILITY**: Margins (gross, operating, profit), ROA, ROE, revenue growth, earnings growth
- **RISK & SHORT INTEREST**: Shares short, short ratio, short % of float, total cash, total debt, debt/equity, current ratio, quick ratio, governance risk scores (audit/board/compensation/overall, scale 1-10)
- **GROWTH & CASH POSITION**: Revenue growth, earnings growth, forward EPS, forward P/E, total cash, cash per share, free cash flow, operating cash flow, shares outstanding, float, insider/institutional ownership %

### Examples

```bash
# Get full company profile for TSLA
python3 {baseDir}/scripts/fetch_profile.py TSLA

# Get only valuation metrics
python3 {baseDir}/scripts/fetch_profile.py AAPL --section valuation

# Check short interest and risk scores
python3 {baseDir}/scripts/fetch_profile.py RKLB --section risk --pretty

# Check growth and cash position
python3 {baseDir}/scripts/fetch_profile.py LUNR --section growth --pretty
```
