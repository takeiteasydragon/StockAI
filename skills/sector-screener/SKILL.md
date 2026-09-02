---
name: sector-screener
description: "Build a filtered stock universe from ETF holdings and industry peers. Use when users want to discover all stocks in a sector/theme (e.g., space, AI, clean energy), screen stocks by price/market cap/industry, or build a watchlist from ETF-based sector coverage. Combines yfinance ETF data with Finnhub peer discovery for comprehensive coverage."
tools: Bash, Read
metadata: {"openclaw":{"requires":{"bins":["python3"],"env":["FINNHUB_API_KEY"]},"emoji":"🔭"}}
---

# Sector Screener Skill

Discover and filter stocks within a sector or theme by combining ETF holdings, Finnhub peer networks, and optional manual supplements.

## How It Works

1. **ETF Holdings**: Pulls top holdings from one or more theme ETFs via yfinance
2. **Peer Expansion**: For each discovered stock, queries Finnhub `/stock/peers` to find related companies
3. **Industry Filter**: Uses Finnhub `/stock/profile2` to classify each stock by `finnhubIndustry`, keeping only relevant industries
4. **Supplement List**: Merges in any manually-maintained tickers from a JSON file (for new IPOs or micro-caps not yet in ETFs)
5. **Price/Market Cap Screen**: Fetches current price and market cap via yfinance, applies user-defined filters
6. **Output**: Sorted table of qualifying stocks with key metrics

## Usage

```bash
python3 {baseDir}/scripts/screen_sector.py --etfs UFO ARKX ROKT [OPTIONS]
```

### Arguments

| Argument | Description |
|---|---|
| `--etfs` | One or more ETF ticker symbols to extract holdings from (required) |
| `--industries` | Finnhub industry names to keep (default: "Aerospace & Defense") |
| `--max-price` | Maximum stock price filter (e.g., 20.0) |
| `--min-price` | Minimum stock price filter (e.g., 1.0) |
| `--min-mcap` | Minimum market cap in millions (e.g., 100) |
| `--max-mcap` | Maximum market cap in millions |
| `--supplement` | Path to JSON file with additional ticker symbols to include |
| `--peers-depth` | Peer discovery depth: 0=ETF only, 1=one round of peers (default: 1) |
| `--sort` | Sort output by: price, mcap, name (default: mcap) |
| `--pretty` | Human-readable formatted output |

### Supplement File Format

```json
{
  "tickers": ["SATL", "SIDU", "FLY"],
  "note": "Manually added: new IPOs and micro-caps not yet in ETFs"
}
```

### Examples

```bash
# Space sector: all stocks from 3 ETFs, filtered to Aerospace & Defense, price <= $20
python3 {baseDir}/scripts/screen_sector.py \
  --etfs UFO ARKX ROKT \
  --industries "Aerospace & Defense" \
  --max-price 20 --pretty

# Broader search: include Technology industry too
python3 {baseDir}/scripts/screen_sector.py \
  --etfs UFO ARKX ROKT \
  --industries "Aerospace & Defense" "Technology" \
  --max-price 20 --pretty

# With supplement list for micro-caps
python3 {baseDir}/scripts/screen_sector.py \
  --etfs UFO ARKX ROKT \
  --industries "Aerospace & Defense" \
  --max-price 20 \
  --supplement {baseDir}/data/space_supplement.json --pretty

# No peer expansion (faster, ETF holdings only)
python3 {baseDir}/scripts/screen_sector.py \
  --etfs UFO ARKX ROKT --peers-depth 0 --pretty
```

## Environment Variables

- `FINNHUB_API_KEY` - Required for peer discovery and industry classification. Get one at https://finnhub.io/register

## Data Sources

- **yfinance**: ETF top holdings, stock price, market cap
- **Finnhub (free tier)**: `/stock/peers` (peer discovery), `/stock/profile2` (industry classification)
