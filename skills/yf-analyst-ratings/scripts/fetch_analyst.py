#!/usr/bin/env python3
"""Fetch analyst recommendations, price targets, and earnings estimates using yfinance."""

import argparse
import yfinance as yf


def print_targets(ticker, pretty: bool) -> None:
    print("=== PRICE TARGETS ===")
    try:
        targets = ticker.analyst_price_targets
        if targets is None:
            print("No data available.")
            return
        if pretty:
            for k, v in targets.items():
                print(f"  {k:>10}: ${v:,.2f}" if isinstance(v, (int, float)) else f"  {k:>10}: {v}")
        else:
            for k, v in targets.items():
                print(f"{k}: {v}")
    except Exception as e:
        print(f"Unavailable: {e}")


def print_recommendations(ticker, pretty: bool) -> None:
    print("\n=== RECOMMENDATIONS SUMMARY ===")
    try:
        rec = ticker.recommendations_summary
        if rec is None or rec.empty:
            print("No data available.")
            return
        print(rec.to_string())
    except Exception as e:
        print(f"Unavailable: {e}")


def print_upgrades(ticker, pretty: bool) -> None:
    print("\n=== RECENT UPGRADES/DOWNGRADES (last 10) ===")
    try:
        ud = ticker.upgrades_downgrades
        if ud is None or ud.empty:
            print("No data available.")
            return
        print(ud.head(10).to_string())
    except Exception as e:
        print(f"Unavailable: {e}")


def print_earnings(ticker, pretty: bool) -> None:
    print("\n=== EARNINGS ESTIMATES ===")
    try:
        est = ticker.earnings_estimate
        if est is None or est.empty:
            print("No data available.")
        else:
            print(est.to_string())
    except Exception as e:
        print(f"Unavailable: {e}")

    print("\n=== EARNINGS DATES ===")
    try:
        dates = ticker.earnings_dates
        if dates is None or dates.empty:
            print("No data available.")
        else:
            print(dates.head(4).to_string())
    except Exception as e:
        print(f"Unavailable: {e}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("symbol")
    parser.add_argument("--section", default="all",
                        choices=["targets", "recommendations", "upgrades", "earnings", "all"])
    parser.add_argument("--pretty", action="store_true", help="Human-readable formatted output")
    args = parser.parse_args()

    ticker = yf.Ticker(args.symbol)

    sections = {
        "targets": print_targets,
        "recommendations": print_recommendations,
        "upgrades": print_upgrades,
        "earnings": print_earnings,
    }

    if args.section == "all":
        for fn in sections.values():
            fn(ticker, args.pretty)
    else:
        sections[args.section](ticker, args.pretty)


if __name__ == "__main__":
    main()
