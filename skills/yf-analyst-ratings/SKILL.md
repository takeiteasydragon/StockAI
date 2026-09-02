---
name: yf-analyst-ratings
description: "Fetch analyst recommendations, price targets, rating upgrades/downgrades, and earnings estimates. Use when users ask about analyst opinions, target prices, buy/sell ratings, EPS estimates, or rating changes for a given ticker symbol."
tools: Bash, Read
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":[]},"emoji":"🎯"}}
---

# Analyst Ratings Skill

Fetch analyst recommendations, price targets, upgrades/downgrades, and earnings estimates for a stock ticker.

## Usage

```bash
python3 {baseDir}/scripts/fetch_analyst.py SYMBOL [--section SECTION]
```

### Arguments

- `SYMBOL` (required): Stock ticker symbol (e.g., TSLA, AAPL, MSFT)
- `--section`: Which data section to return. Valid values: `targets`, `recommendations`, `upgrades`, `earnings`, `all`. Default: `all`

### Output Sections

- **PRICE TARGETS**: Current price vs analyst low/mean/median/high targets
- **RECOMMENDATIONS**: Current consensus (buy/hold/sell counts)
- **UPGRADES/DOWNGRADES**: Recent rating changes by firm (last 10 entries)
- **EARNINGS ESTIMATES**: EPS estimates for current/next quarter and year

### Examples

```bash
# Get all analyst data for TSLA
python3 {baseDir}/scripts/fetch_analyst.py TSLA

# Get only recent upgrades/downgrades
python3 {baseDir}/scripts/fetch_analyst.py AAPL --section upgrades

# Get earnings estimates
python3 {baseDir}/scripts/fetch_analyst.py MSFT --section earnings
```
