#!/usr/bin/env python3
"""Fetch ownership data: major holders, institutional holders, insider transactions using yfinance."""

import argparse
import yfinance as yf


def fmt_df(df, pretty: bool):
    """Optionally format dollar/share columns for human readability."""
    if not pretty:
        return df
    df = df.copy()
    for col in df.columns:
        if col in ("Value",):
            df[col] = df[col].apply(lambda x: f"${x:,.0f}" if x and x == x else "N/A")
        elif col in ("Shares",):
            df[col] = df[col].apply(lambda x: f"{x:,.0f}" if x and x == x else "N/A")
    return df


def print_major(ticker, pretty: bool) -> None:
    print("=== MAJOR HOLDERS ===")
    try:
        mh = ticker.major_holders
        if mh is None or mh.empty:
            print("No data available.")
            return
        print(mh.to_string())
    except Exception as e:
        print(f"Unavailable: {e}")


def print_institutional(ticker, pretty: bool) -> None:
    print("\n=== TOP INSTITUTIONAL HOLDERS ===")
    try:
        ih = ticker.institutional_holders
        if ih is None or ih.empty:
            print("No data available.")
            return
        print(fmt_df(ih.head(15), pretty).to_string())
    except Exception as e:
        print(f"Unavailable: {e}")


def print_insider(ticker, pretty: bool) -> None:
    print("\n=== RECENT INSIDER TRANSACTIONS ===")
    try:
        it = ticker.insider_transactions
        if it is None or it.empty:
            print("No data available.")
            return
        print(fmt_df(it.head(15), pretty).to_string())
    except Exception as e:
        print(f"Unavailable: {e}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("symbol")
    parser.add_argument("--section", default="all",
                        choices=["major", "institutional", "insider", "all"])
    parser.add_argument("--pretty", action="store_true", help="Human-readable formatted output")
    args = parser.parse_args()

    ticker = yf.Ticker(args.symbol)

    sections = {
        "major": print_major,
        "institutional": print_institutional,
        "insider": print_insider,
    }

    if args.section == "all":
        for fn in sections.values():
            fn(ticker, args.pretty)
    else:
        sections[args.section](ticker, args.pretty)


if __name__ == "__main__":
    main()
