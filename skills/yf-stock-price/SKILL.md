---
name: yf-stock-price
description: "Fetch historical stock price data, detect significant price movements, and compute technical indicators (SMA, RSI, MACD, Bollinger Bands). Use when users ask about stock prices, price history, price changes, significant moves, technical analysis, support/resistance levels, momentum, or overbought/oversold conditions for a given ticker symbol."
tools: Bash, Read
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":[]},"emoji":"📈"}}
---

# Stock Price Skill

Fetch historical OHLCV (Open, High, Low, Close, Volume) data for a stock ticker, optionally detect significant price movements, and compute technical indicators.

## Usage

```bash
python3 {baseDir}/scripts/fetch_price.py SYMBOL [--period PERIOD] [--threshold THRESHOLD] [--indicators] [--pretty]
```

### Arguments

- `SYMBOL` (required): Stock ticker symbol (e.g., TSLA, AAPL, MSFT)
- `--period`: Time period for historical data. Valid values: `7d`, `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`, `max`. Default: `1mo`
- `--threshold`: Percentage threshold for detecting significant moves (e.g., `5.0` for 5%). If omitted, move detection is skipped.
- `--indicators`: Compute technical indicators (SMA 20/50/200, RSI 14, MACD, Bollinger Bands, Volume SMA 20). Outputs a signal summary with buy/sell hints.
- `--pretty`: Human-readable formatted output

### Output Sections

1. **PRICE DATA**: A table of daily OHLCV data with date index
2. **SIGNIFICANT MOVES** (if --threshold): Dates where the absolute daily % change meets or exceeds the threshold
3. **TECHNICAL INDICATORS** (if --indicators): SMA, RSI, MACD, Bollinger values for each day
4. **SIGNAL SUMMARY** (if --indicators): Latest indicator values with interpretations (OVERBOUGHT/OVERSOLD, BULLISH/BEARISH, ABOVE/BELOW moving averages)

### Examples

```bash
# Get 1 month of TSLA price data
python3 {baseDir}/scripts/fetch_price.py TSLA

# Get 3 months of AAPL data and detect moves >= 5%
python3 {baseDir}/scripts/fetch_price.py AAPL --period 3mo --threshold 5.0

# Technical analysis for RKLB over 6 months
python3 {baseDir}/scripts/fetch_price.py RKLB --period 6mo --indicators --pretty

# Full analysis: price + moves + technicals
python3 {baseDir}/scripts/fetch_price.py LUNR --period 1y --threshold 5.0 --indicators --pretty
```
