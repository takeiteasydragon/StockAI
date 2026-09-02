---
name: yf-insider-holdings
description: "Fetch ownership data including major holders, institutional holders, and insider transactions. Use when users ask about who owns a stock, institutional ownership, insider buying/selling, or ownership changes."
tools: Bash, Read
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":[]},"emoji":"👥"}}
---

# Insider & Holdings Skill

Fetch ownership and insider transaction data for a stock ticker.

## Usage

```bash
python3 {baseDir}/scripts/fetch_holdings.py SYMBOL [--section SECTION]
```

### Arguments

- `SYMBOL` (required): Stock ticker symbol (e.g., TSLA, AAPL, MSFT)
- `--section`: Which data section to return. Valid values: `major`, `institutional`, `insider`, `all`. Default: `all`

### Output Sections

- **MAJOR HOLDERS**: Breakdown of insider vs institutional ownership percentages
- **INSTITUTIONAL HOLDERS**: Top institutional shareholders with share counts and values
- **INSIDER TRANSACTIONS**: Recent insider buy/sell transactions with dates and amounts

### Examples

```bash
# Get all ownership data for TSLA
python3 {baseDir}/scripts/fetch_holdings.py TSLA

# Get only institutional holders
python3 {baseDir}/scripts/fetch_holdings.py AAPL --section institutional

# Get insider transactions
python3 {baseDir}/scripts/fetch_holdings.py MSFT --section insider
```
