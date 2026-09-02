---
name: yf-peer-comparison
description: "Compare multiple stocks side-by-side across valuation, growth, risk, and cash health metrics. Use when users want to compare stocks, evaluate peers, rank companies, decide between investment candidates, or build a comparison table for multiple tickers."
tools: Bash, Read
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":[]},"emoji":"⚖️"}}
---

# Peer Comparison Skill

Compare multiple stocks side-by-side with key financial metrics in a single table.

## Usage

```bash
python3 {baseDir}/scripts/compare_peers.py SYMBOL1 SYMBOL2 [SYMBOL3 ...] [--metrics GROUPS] [--pretty]
```

### Arguments

- `SYMBOLS` (required): Two or more stock ticker symbols to compare
- `--metrics`: Comma-separated metric groups to include. Valid groups: `valuation`, `growth`, `profitability`, `risk`, `cash`, `all`. Default: `all`
- `--sort`: Sort columns by a metric (e.g., `mcap`, `price`, `revenue_growth`). Default: no sort (input order)
- `--pretty`: Human-readable formatted output

### Metric Groups

- **valuation**: Price, market cap, P/E, P/B, P/S, EV/EBITDA, beta
- **growth**: Revenue growth, earnings growth, forward EPS, forward P/E, 52-week change
- **profitability**: Gross/operating/profit margins, ROA, ROE
- **risk**: Short interest (%, ratio), debt/equity, current ratio, overall risk score
- **cash**: Total cash, total debt, free cash flow, operating cash flow, cash runway (months)

### Examples

```bash
# Full comparison of 3 space stocks
python3 {baseDir}/scripts/compare_peers.py SPIR RDW LUNR --pretty

# Compare only valuation and growth
python3 {baseDir}/scripts/compare_peers.py RKLB LUNR FLY ASTS --metrics valuation,growth --pretty

# Compare with sorting by market cap
python3 {baseDir}/scripts/compare_peers.py SPIR RDW LUNR SATL --sort mcap --pretty
```
