#!/usr/bin/env python3
"""Sector screener: discover and filter stocks from ETF holdings + Finnhub peers."""

import argparse
import json
import os
import sys
import time

import requests
import yfinance as yf


FINNHUB_BASE = "https://finnhub.io/api/v1"


def get_finnhub_key():
    key = os.environ.get("FINNHUB_API_KEY", "")
    if not key:
        print("WARNING: FINNHUB_API_KEY not set. Peer discovery and industry filter disabled.",
              file=sys.stderr)
    return key


def etf_top_holdings(etf_symbol: str) -> list[str]:
    """Get top holdings tickers from an ETF via yfinance."""
    try:
        etf = yf.Ticker(etf_symbol)
        fd = etf.funds_data
        th = fd.top_holdings
        if th is not None and not th.empty:
            tickers = [str(s) for s in th.index.tolist()]
            # Filter out non-US tickers (contain . or :)
            us_tickers = [t for t in tickers if "." not in t and ":" not in t]
            return us_tickers
    except Exception as e:
        print(f"WARNING: Could not get holdings for {etf_symbol}: {e}", file=sys.stderr)
    return []


def finnhub_peers(symbol: str, api_key: str) -> list[str]:
    """Get peer companies from Finnhub."""
    if not api_key:
        return []
    try:
        r = requests.get(
            f"{FINNHUB_BASE}/stock/peers",
            params={"symbol": symbol, "token": api_key},
            timeout=10,
        )
        if r.status_code == 200:
            peers = r.json()
            if isinstance(peers, list):
                return [p for p in peers if "." not in p and ":" not in p]
    except Exception:
        pass
    return []


def finnhub_industry(symbol: str, api_key: str) -> str | None:
    """Get Finnhub industry classification for a symbol."""
    if not api_key:
        return None
    try:
        r = requests.get(
            f"{FINNHUB_BASE}/stock/profile2",
            params={"symbol": symbol, "token": api_key},
            timeout=10,
        )
        if r.status_code == 200:
            data = r.json()
            return data.get("finnhubIndustry")
    except Exception:
        pass
    return None


def get_stock_info(symbol: str) -> dict | None:
    """Get basic stock info from yfinance."""
    try:
        info = yf.Ticker(symbol).info
        if info and info.get("quoteType") is not None:
            return {
                "symbol": symbol,
                "name": info.get("longName") or info.get("shortName") or symbol,
                "price": info.get("currentPrice") or info.get("regularMarketPrice"),
                "mcap": info.get("marketCap"),
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "exchange": info.get("exchange"),
            }
    except Exception:
        pass
    return None


def load_supplement(path: str) -> list[str]:
    """Load supplementary tickers from JSON file."""
    try:
        with open(path) as f:
            data = json.load(f)
        return data.get("tickers", [])
    except Exception as e:
        print(f"WARNING: Could not load supplement file {path}: {e}", file=sys.stderr)
        return []


def fmt_mcap(val):
    if val is None:
        return "N/A"
    if val >= 1e12:
        return f"${val / 1e12:.2f}T"
    if val >= 1e9:
        return f"${val / 1e9:.2f}B"
    if val >= 1e6:
        return f"${val / 1e6:.0f}M"
    return f"${val:,.0f}"


def main():
    parser = argparse.ArgumentParser(description="Sector stock screener")
    parser.add_argument("--etfs", nargs="+", required=True, help="ETF symbols to scan")
    parser.add_argument("--industries", nargs="+", default=["Aerospace & Defense"],
                        help="Finnhub industry names to keep")
    parser.add_argument("--max-price", type=float, default=None, help="Max stock price")
    parser.add_argument("--min-price", type=float, default=None, help="Min stock price")
    parser.add_argument("--min-mcap", type=float, default=None, help="Min market cap (millions)")
    parser.add_argument("--max-mcap", type=float, default=None, help="Max market cap (millions)")
    parser.add_argument("--supplement", default=None, help="Path to supplement JSON file")
    parser.add_argument("--peers-depth", type=int, default=1, choices=[0, 1],
                        help="Peer discovery depth (0=ETF only, 1=one round)")
    parser.add_argument("--sort", default="mcap", choices=["price", "mcap", "name"])
    parser.add_argument("--pretty", action="store_true", help="Human-readable output")
    args = parser.parse_args()

    api_key = get_finnhub_key()

    # --- Phase 1: Collect candidate tickers ---
    print("=== PHASE 1: Discovering tickers ===", file=sys.stderr)
    candidates = set()

    # From ETFs
    for etf in args.etfs:
        holdings = etf_top_holdings(etf)
        print(f"  {etf}: {len(holdings)} holdings -> {holdings}", file=sys.stderr)
        candidates.update(holdings)

    # From supplement file
    if args.supplement:
        supp = load_supplement(args.supplement)
        print(f"  Supplement: {len(supp)} tickers -> {supp}", file=sys.stderr)
        candidates.update(supp)

    print(f"  After ETF + supplement: {len(candidates)} unique tickers", file=sys.stderr)

    # Peer expansion
    if args.peers_depth >= 1 and api_key:
        seed_tickers = list(candidates)
        peer_count = 0
        for sym in seed_tickers:
            peers = finnhub_peers(sym, api_key)
            new_peers = [p for p in peers if p not in candidates]
            candidates.update(new_peers)
            peer_count += len(new_peers)
            time.sleep(0.1)  # Rate limiting: Finnhub free = 60/min
        print(f"  After peer expansion: {len(candidates)} (+{peer_count} from peers)", file=sys.stderr)

    # --- Phase 2: Industry filter ---
    print("\n=== PHASE 2: Industry classification ===", file=sys.stderr)
    target_industries = set(i.lower() for i in args.industries)
    filtered = []
    skipped_industry = []

    if api_key:
        for sym in sorted(candidates):
            ind = finnhub_industry(sym, api_key)
            if ind and ind.lower() in target_industries:
                filtered.append(sym)
            elif ind:
                skipped_industry.append((sym, ind))
            else:
                # Unknown industry - include but mark
                filtered.append(sym)
            time.sleep(0.1)  # Rate limiting
        print(f"  Kept: {len(filtered)} | Skipped (wrong industry): {len(skipped_industry)}", file=sys.stderr)
    else:
        filtered = sorted(candidates)
        print(f"  No API key - keeping all {len(filtered)} tickers (no industry filter)", file=sys.stderr)

    # --- Phase 3: Fetch price data and apply filters ---
    print(f"\n=== PHASE 3: Fetching stock data for {len(filtered)} tickers ===", file=sys.stderr)
    results = []
    for sym in filtered:
        info = get_stock_info(sym)
        if info is None:
            continue

        price = info["price"]
        mcap = info["mcap"]

        # Apply filters
        if price is None:
            continue
        if args.max_price is not None and price > args.max_price:
            continue
        if args.min_price is not None and price < args.min_price:
            continue
        if args.min_mcap is not None and mcap is not None and mcap < args.min_mcap * 1e6:
            continue
        if args.max_mcap is not None and mcap is not None and mcap > args.max_mcap * 1e6:
            continue

        results.append(info)

    # Sort
    if args.sort == "price":
        results.sort(key=lambda x: x["price"] or 0)
    elif args.sort == "mcap":
        results.sort(key=lambda x: x["mcap"] or 0, reverse=True)
    elif args.sort == "name":
        results.sort(key=lambda x: x["name"])

    # --- Output ---
    print(f"\n=== SECTOR SCREENER RESULTS ({len(results)} stocks) ===")

    if not results:
        print("No stocks matched the given filters.")
        return

    if args.pretty:
        # Header
        print(f"{'Symbol':<8} {'Name':<35} {'Price':>8} {'Market Cap':>12} {'Sector':<20} {'Industry':<25}")
        print("-" * 112)
        for r in results:
            price_str = f"${r['price']:.2f}" if r["price"] else "N/A"
            mcap_str = fmt_mcap(r["mcap"])
            sector = (r["sector"] or "N/A")[:20]
            industry = (r["industry"] or "N/A")[:25]
            name = (r["name"] or "N/A")[:35]
            print(f"{r['symbol']:<8} {name:<35} {price_str:>8} {mcap_str:>12} {sector:<20} {industry:<25}")
    else:
        for r in results:
            print(f"{r['symbol']}\t{r['name']}\t{r['price']}\t{r['mcap']}\t{r['sector']}\t{r['industry']}")

    # Summary
    print(f"\n=== DISCOVERY SUMMARY ===")
    print(f"ETFs scanned: {', '.join(args.etfs)}")
    print(f"Industry filter: {', '.join(args.industries)}")
    print(f"Total candidates discovered: {len(candidates)}")
    print(f"After industry filter: {len(filtered)}")
    print(f"After price/mcap filter: {len(results)}")
    if skipped_industry:
        industries_seen = {}
        for sym, ind in skipped_industry:
            industries_seen.setdefault(ind, []).append(sym)
        print(f"\nSkipped industries:")
        for ind, syms in sorted(industries_seen.items()):
            print(f"  {ind}: {', '.join(syms[:5])}{'...' if len(syms) > 5 else ''}")


if __name__ == "__main__":
    main()
