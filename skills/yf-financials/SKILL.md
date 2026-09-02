---
name: yf-financials
description: "Fetch financial statements and cash runway analysis. Use when users ask about revenue, earnings, profit, debt, assets, cash flow, financial health, cash burn rate, runway, dilution risk, or how long a company can survive without raising money."
tools: Bash, Read
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":[]},"emoji":"📊"}}
---

# Financials Skill

Fetch financial statements (income statement, balance sheet, cash flow) for a stock ticker.

## Usage

```bash
python3 {baseDir}/scripts/fetch_financials.py SYMBOL [--statement STATEMENT] [--freq FREQ]
```

### Arguments

- `SYMBOL` (required): Stock ticker symbol (e.g., TSLA, AAPL, MSFT)
- `--statement`: Which statement to return. Valid values: `income`, `balance`, `cashflow`, `runway`, `all`. Default: `all`
- `--freq`: Reporting frequency. Valid values: `annual`, `quarterly`. Default: `annual`
- `--pretty`: Human-readable formatted output

### Output Sections

- **INCOME STATEMENT**: Revenue, COGS, operating income, net income
- **BALANCE SHEET**: Assets, liabilities, equity, cash, debt
- **CASH FLOW**: Operating, investing, financing cash flows
- **CASH RUNWAY ANALYSIS** (via `--statement runway` or included in `all`):
  - Cash on hand, total debt
  - Average quarterly operating and free cash flow (last 4 quarters)
  - Monthly cash burn rate
  - Estimated runway in months/years
  - Dilution risk assessment (HIGH/MODERATE/LOW)
  - Quarter-by-quarter FCF detail

### Examples

```bash
# Get all annual financial statements for TSLA
python3 {baseDir}/scripts/fetch_financials.py TSLA

# Get quarterly income statement
python3 {baseDir}/scripts/fetch_financials.py AAPL --statement income --freq quarterly

# Cash runway analysis (critical for pre-profit companies)
python3 {baseDir}/scripts/fetch_financials.py LUNR --statement runway --pretty

# Get everything including runway
python3 {baseDir}/scripts/fetch_financials.py SPIR --pretty
```
