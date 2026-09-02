#!/usr/bin/env python3
"""Compare multiple stocks side-by-side across key financial metrics."""

import argparse
import sys

import pandas as pd
import yfinance as yf


# --- Metric Definitions ---
# Each metric: (display_name, info_key_or_callable, format_type)
# format_type: dollar, dollar_big, percent, ratio, number, shares, string

VALUATION_METRICS = [
    ("Price", "currentPrice", "dollar"),
    ("Market Cap", "marketCap", "dollar_big"),
    ("Trailing P/E", "trailingPE", "ratio"),
    ("Forward P/E", "forwardPE", "ratio"),
    ("P/B", "priceToBook", "ratio"),
    ("P/S", "priceToSalesTrailing12Months", "ratio"),
    ("EV/EBITDA", "enterpriseToEbitda", "ratio"),
    ("Beta", "beta", "ratio"),
    ("52W Low", "fiftyTwoWeekLow", "dollar"),
    ("52W High", "fiftyTwoWeekHigh", "dollar"),
]

GROWTH_METRICS = [
    ("Revenue Growth", "revenueGrowth", "percent"),
    ("Earnings Growth", "earningsGrowth", "percent"),
    ("Forward EPS", "epsForward", "ratio"),
    ("52W Change", "52WeekChange", "percent"),
    ("Revenue", "totalRevenue", "dollar_big"),
]

PROFITABILITY_METRICS = [
    ("Gross Margin", "grossMargins", "percent"),
    ("Operating Margin", "operatingMargins", "percent"),
    ("Profit Margin", "profitMargins", "percent"),
    ("ROA", "returnOnAssets", "percent"),
    ("ROE", "returnOnEquity", "percent"),
]

RISK_METRICS = [
    ("Short % of Float", "shortPercentOfFloat", "percent"),
    ("Short Ratio", "shortRatio", "ratio"),
    ("Debt/Equity", "debtToEquity", "ratio"),
    ("Current Ratio", "currentRatio", "ratio"),
    ("Quick Ratio", "quickRatio", "ratio"),
    ("Overall Risk (1-10)", "overallRisk", "number"),
    ("Insider Ownership", "heldPercentInsiders", "percent"),
    ("Institutional Own.", "heldPercentInstitutions", "percent"),
]

CASH_METRICS = [
    ("Total Cash", "totalCash", "dollar_big"),
    ("Total Debt", "totalDebt", "dollar_big"),
    ("Free Cash Flow", "freeCashflow", "dollar_big"),
    ("Operating CF", "operatingCashflow", "dollar_big"),
    ("Cash/Share", "totalCashPerShare", "dollar"),
]

METRIC_GROUPS = {
    "valuation": VALUATION_METRICS,
    "growth": GROWTH_METRICS,
    "profitability": PROFITABILITY_METRICS,
    "risk": RISK_METRICS,
    "cash": CASH_METRICS,
}

# Sortable keys map to info dict keys
SORT_KEYS = {
    "price": "currentPrice",
    "mcap": "marketCap",
    "pe": "trailingPE",
    "pb": "priceToBook",
    "revenue_growth": "revenueGrowth",
    "margin": "grossMargins",
    "short": "shortPercentOfFloat",
    "beta": "beta",
}


def fmt_val(val, fmt_type):
    if val is None:
        return "N/A"
    try:
        val = float(val)
    except (TypeError, ValueError):
        return str(val)

    if fmt_type == "dollar":
        return f"${val:,.2f}"
    elif fmt_type == "dollar_big":
        if abs(val) >= 1e12:
            return f"${val / 1e12:.2f}T"
        if abs(val) >= 1e9:
            return f"${val / 1e9:.2f}B"
        if abs(val) >= 1e6:
            return f"${val / 1e6:.0f}M"
        return f"${val:,.0f}"
    elif fmt_type == "percent":
        return f"{val * 100:.1f}%"
    elif fmt_type == "ratio":
        return f"{val:.2f}"
    elif fmt_type == "shares":
        return f"{val:,.0f}"
    elif fmt_type == "number":
        return f"{val:.0f}"
    return str(val)


def compute_runway(symbol):
    """Compute cash runway months from quarterly data."""
    try:
        ticker = yf.Ticker(symbol)
        bs = ticker.quarterly_balance_sheet
        cf = ticker.quarterly_cash_flow

        if bs is None or bs.empty or cf is None or cf.empty:
            return None

        # Cash
        cash = None
        for key in ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"]:
            if key in bs.index:
                val = bs.iloc[bs.index.get_loc(key), 0]
                if pd.notna(val):
                    cash = float(val)
                    break

        # Average quarterly FCF
        fcf_vals = []
        for i in range(min(4, cf.shape[1])):
            if "Free Cash Flow" in cf.index:
                val = cf.iloc[cf.index.get_loc("Free Cash Flow"), i]
                if pd.notna(val):
                    fcf_vals.append(float(val))

        if not fcf_vals or cash is None:
            return None

        avg_fcf = sum(fcf_vals) / len(fcf_vals)
        if avg_fcf >= 0:
            return float("inf")  # FCF positive = infinite runway

        monthly_burn = abs(avg_fcf) / 3.0
        return cash / monthly_burn
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser(description="Compare stocks side-by-side")
    parser.add_argument("symbols", nargs="+", help="Stock ticker symbols to compare")
    parser.add_argument("--metrics", default="all",
                        help="Comma-separated metric groups: valuation,growth,profitability,risk,cash,all")
    parser.add_argument("--sort", default=None,
                        help="Sort by: price, mcap, pe, pb, revenue_growth, margin, short, beta")
    parser.add_argument("--pretty", action="store_true", help="Human-readable output")
    args = parser.parse_args()

    if len(args.symbols) < 2:
        print("ERROR: Need at least 2 symbols to compare.")
        sys.exit(1)

    # Determine which metric groups to show
    if args.metrics == "all":
        groups = list(METRIC_GROUPS.keys())
    else:
        groups = [g.strip() for g in args.metrics.split(",")]
        for g in groups:
            if g not in METRIC_GROUPS:
                print(f"ERROR: Unknown metric group '{g}'. Valid: {', '.join(METRIC_GROUPS.keys())}")
                sys.exit(1)

    # Fetch data for all symbols
    print(f"Fetching data for {len(args.symbols)} stocks...", file=sys.stderr)
    stock_data = {}
    for sym in args.symbols:
        try:
            info = yf.Ticker(sym).info
            if info and info.get("quoteType") is not None:
                stock_data[sym] = info
            else:
                print(f"WARNING: No data for {sym}", file=sys.stderr)
        except Exception as e:
            print(f"WARNING: Error fetching {sym}: {e}", file=sys.stderr)

    if len(stock_data) < 2:
        print("ERROR: Could not fetch data for enough symbols.")
        sys.exit(1)

    # Sort if requested
    symbols = list(stock_data.keys())
    if args.sort and args.sort in SORT_KEYS:
        sort_key = SORT_KEYS[args.sort]
        symbols.sort(key=lambda s: stock_data[s].get(sort_key) or 0, reverse=True)

    # Compute cash runway for each symbol if cash group is requested
    runway_data = {}
    if "cash" in groups:
        for sym in symbols:
            runway_data[sym] = compute_runway(sym)

    # Build output
    # Column width
    label_width = 22
    col_width = max(12, max(len(s) for s in symbols) + 2)

    # Header
    header = f"{'Metric':<{label_width}}"
    for sym in symbols:
        header += f"{sym:>{col_width}}"
    separator = "-" * len(header)

    print(f"\n=== PEER COMPARISON ({len(symbols)} stocks) ===\n")

    # Company names
    print(f"{'Company':<{label_width}}", end="")
    for sym in symbols:
        name = stock_data[sym].get("shortName", sym)
        if len(name) > col_width - 1:
            name = name[:col_width - 4] + "..."
        print(f"{name:>{col_width}}", end="")
    print()
    print(separator)

    for group_name in groups:
        metrics = METRIC_GROUPS[group_name]
        print(f"\n  [{group_name.upper()}]")

        for display_name, info_key, fmt_type in metrics:
            if args.pretty:
                row = f"  {display_name:<{label_width - 2}}"
            else:
                row = f"{info_key:<{label_width}}"

            for sym in symbols:
                val = stock_data[sym].get(info_key)
                if args.pretty:
                    row += f"{fmt_val(val, fmt_type):>{col_width}}"
                else:
                    row += f"{val if val is not None else 'N/A':>{col_width}}"
            print(row)

        # Add runway row to cash group
        if group_name == "cash" and runway_data:
            if args.pretty:
                row = f"  {'Cash Runway':<{label_width - 2}}"
                for sym in symbols:
                    r = runway_data.get(sym)
                    if r is None:
                        row += f"{'N/A':>{col_width}}"
                    elif r == float("inf"):
                        row += f"{'FCF+':>{col_width}}"
                    else:
                        row += f"{f'{r:.0f} mo':>{col_width}}"
                print(row)

                # Dilution risk row
                row = f"  {'Dilution Risk':<{label_width - 2}}"
                for sym in symbols:
                    r = runway_data.get(sym)
                    if r is None:
                        row += f"{'N/A':>{col_width}}"
                    elif r == float("inf"):
                        row += f"{'LOW':>{col_width}}"
                    elif r < 12:
                        row += f"{'HIGH':>{col_width}}"
                    elif r < 24:
                        row += f"{'MODERATE':>{col_width}}"
                    else:
                        row += f"{'LOW':>{col_width}}"
                print(row)

    print()


if __name__ == "__main__":
    main()
