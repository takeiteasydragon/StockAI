#!/usr/bin/env python3
"""Fetch economic time series data or search for series from FRED."""

import argparse
import os
import sys
from datetime import datetime, timedelta

from dotenv import load_dotenv
from fredapi import Fred

load_dotenv()


def get_api_key():
    key = os.environ.get("FRED_API_KEY")
    if not key:
        print(
            "Error: FRED_API_KEY environment variable not set.\n"
            "Sign up for a free API key at: https://fred.stlouisfed.org/docs/api/api_key.html\n"
            "Then set it: export FRED_API_KEY=your_key_here",
            file=sys.stderr,
        )
        sys.exit(1)
    return key


def fetch_series(fred, series_id, start, end):
    """Fetch time series data for a FRED series."""
    try:
        data = fred.get_series(series_id, observation_start=start, observation_end=end)
    except ValueError as e:
        print(f"Error: Invalid series ID '{series_id}': {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        error_msg = str(e)
        if "Bad Request" in error_msg or "not found" in error_msg.lower():
            print(f"Error: Series '{series_id}' not found on FRED.", file=sys.stderr)
            sys.exit(1)
        raise
    return data


def get_series_info(fred, series_id):
    """Get metadata for a FRED series."""
    try:
        info = fred.get_series_info(series_id)
        return info
    except Exception:
        return None


def search_series(fred, query, limit):
    """Search FRED for series matching a keyword."""
    try:
        results = fred.search(query, limit=limit)
    except Exception as e:
        print(f"Error: Search failed: {e}", file=sys.stderr)
        sys.exit(1)
    return results


def format_raw_series(data):
    """Format time series as tab-separated table."""
    lines = ["date\tvalue"]
    for date, value in data.items():
        date_str = date.strftime("%Y-%m-%d")
        val_str = "" if (value != value) else str(value)  # NaN check
        lines.append(f"{date_str}\t{val_str}")
    return "\n".join(lines)


def format_pretty_series(data, info):
    """Format time series with context."""
    lines = []
    if info is not None:
        title = info.get("title", "Unknown")
        units = info.get("units", "Unknown")
        frequency = info.get("frequency", "Unknown")
        lines.append(f"Series: {title}")
        lines.append(f"Units: {units}")
        lines.append(f"Frequency: {frequency}")
        lines.append("")

    # Filter out NaN values for display
    valid_data = [(d, v) for d, v in data.items() if v == v]

    if not valid_data:
        lines.append("No data available for the specified range.")
        return "\n".join(lines)

    lines.append(f"{'Date':<14} {'Value':>12}")
    lines.append("-" * 28)
    for date, value in valid_data:
        date_str = date.strftime("%Y-%m-%d")
        lines.append(f"{date_str:<14} {value:>12.4f}")

    lines.append(f"\nTotal observations: {len(valid_data)}")
    return "\n".join(lines)


def format_raw_search(results):
    """Format search results as tab-separated table."""
    lines = ["series_id\ttitle\tfrequency\tunits"]
    for series_id, row in results.iterrows():
        title = str(row.get("title", "")).replace("\t", " ")
        frequency = str(row.get("frequency", ""))
        units = str(row.get("units", "")).replace("\t", " ")
        lines.append(f"{series_id}\t{title}\t{frequency}\t{units}")
    return "\n".join(lines)


def format_pretty_search(results):
    """Format search results as human-readable list."""
    if results.empty:
        return "No series found matching your search."
    lines = [f"Found {len(results)} series:", ""]
    for series_id, row in results.iterrows():
        title = row.get("title", "Unknown")
        frequency = row.get("frequency", "")
        units = row.get("units", "")
        lines.append(f"  {series_id}")
        lines.append(f"    Title: {title}")
        if frequency:
            lines.append(f"    Frequency: {frequency}")
        if units:
            lines.append(f"    Units: {units}")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Fetch economic time series data from FRED."
    )
    parser.add_argument(
        "series_id",
        nargs="?",
        help="FRED series ID (e.g., CPIAUCSL, DGS10, VIXCLS)",
    )
    parser.add_argument(
        "--start",
        help="Start date YYYY-MM-DD (default: 6 months ago)",
    )
    parser.add_argument(
        "--end",
        help="End date YYYY-MM-DD (default: today)",
    )
    parser.add_argument(
        "--search",
        help="Search FRED for series by keyword (mutually exclusive with SERIES_ID)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Max results for search (default: 10)",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Human-readable formatted output",
    )
    args = parser.parse_args()

    # Validate arguments
    if args.search and args.series_id:
        parser.error("--search and SERIES_ID are mutually exclusive.")
    if not args.search and not args.series_id:
        parser.error("Either SERIES_ID or --search is required.")

    api_key = get_api_key()
    fred = Fred(api_key=api_key)

    try:
        if args.search:
            results = search_series(fred, args.search, args.limit)
            if args.pretty:
                print(format_pretty_search(results))
            else:
                print(format_raw_search(results))
        else:
            end_date = args.end or datetime.now().strftime("%Y-%m-%d")
            start_date = args.start or (
                datetime.now() - timedelta(days=182)
            ).strftime("%Y-%m-%d")

            data = fetch_series(fred, args.series_id, start_date, end_date)

            if data.empty:
                print(
                    f"No data found for series '{args.series_id}' "
                    f"between {start_date} and {end_date}.",
                    file=sys.stderr,
                )
                sys.exit(1)

            if args.pretty:
                info = get_series_info(fred, args.series_id)
                print(format_pretty_series(data, info))
            else:
                print(format_raw_series(data))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
