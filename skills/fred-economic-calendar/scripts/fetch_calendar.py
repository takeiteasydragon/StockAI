#!/usr/bin/env python3
"""Look up economic data releases on a specific date or find release dates for a series."""

import argparse
import json
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.stlouisfed.org/fred"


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


def fetch_releases_by_date(date, api_key):
    """Fetch all economic releases on a given date."""
    url = f"{BASE_URL}/releases/dates"
    params = {
        "realtime_start": date,
        "realtime_end": date,
        "api_key": api_key,
        "file_type": "json",
    }
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if "release_dates" not in data:
        return []
    return data["release_dates"]


def fetch_release_dates_for_series(series_id, api_key):
    """Get the release_id for a series, then fetch its recent release dates."""
    # Step 1: get release_id
    url = f"{BASE_URL}/series/release"
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
    }
    resp = requests.get(url, params=params, timeout=30)
    if resp.status_code == 400:
        error_data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
        msg = error_data.get("error_message", f"Invalid series ID: {series_id}")
        print(f"Error: {msg}", file=sys.stderr)
        sys.exit(1)
    resp.raise_for_status()
    data = resp.json()
    if "releases" not in data or len(data["releases"]) == 0:
        print(f"Error: No release found for series '{series_id}'.", file=sys.stderr)
        sys.exit(1)
    release = data["releases"][0]
    release_id = release["id"]
    release_name = release["name"]

    # Step 2: get recent release dates
    url = f"{BASE_URL}/release/dates"
    params = {
        "release_id": release_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "desc",
        "limit": 10,
    }
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    dates = data.get("release_dates", [])
    return release_id, release_name, dates


def format_raw_releases(releases):
    """Format releases as tab-separated table."""
    lines = ["release_id\trelease_name\tdate"]
    for r in releases:
        lines.append(f"{r['release_id']}\t{r['release_name']}\t{r['date']}")
    return "\n".join(lines)


def format_pretty_releases(releases, date):
    """Format releases as human-readable list."""
    if not releases:
        return f"No economic releases found on {date}."
    lines = [f"Economic releases on {date}:", ""]
    for r in releases:
        lines.append(f"  - {r['release_name']} (release_id: {r['release_id']})")
    lines.append(f"\nTotal: {len(releases)} release(s)")
    return "\n".join(lines)


def format_raw_series_dates(release_id, release_name, dates):
    """Format series release dates as tab-separated table."""
    lines = ["release_id\trelease_name\tdate"]
    for d in dates:
        date_str = d if isinstance(d, str) else d.get("date", str(d))
        lines.append(f"{release_id}\t{release_name}\t{date_str}")
    return "\n".join(lines)


def format_pretty_series_dates(release_id, release_name, dates):
    """Format series release dates as human-readable list."""
    if not dates:
        return f"No release dates found for '{release_name}'."
    lines = [f"Recent release dates for: {release_name} (release_id: {release_id})", ""]
    for d in dates:
        date_str = d if isinstance(d, str) else d.get("date", str(d))
        lines.append(f"  - {date_str}")
    lines.append(f"\nShowing {len(dates)} most recent date(s)")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Look up FRED economic data releases by date or series."
    )
    parser.add_argument(
        "--date",
        help="Date to check for releases (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--series",
        help="FRED series ID to find release dates for (e.g., CPIAUCSL)",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Human-readable formatted output",
    )
    args = parser.parse_args()

    if not args.date and not args.series:
        parser.error("One of --date or --series is required.")

    api_key = get_api_key()

    try:
        if args.date:
            releases = fetch_releases_by_date(args.date, api_key)
            if args.pretty:
                print(format_pretty_releases(releases, args.date))
            else:
                print(format_raw_releases(releases))
        else:
            release_id, release_name, dates = fetch_release_dates_for_series(
                args.series, api_key
            )
            if args.pretty:
                print(format_pretty_series_dates(release_id, release_name, dates))
            else:
                print(format_raw_series_dates(release_id, release_name, dates))
    except requests.exceptions.HTTPError as e:
        print(f"Error: FRED API request failed: {e}", file=sys.stderr)
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to FRED API. Check your internet connection.", file=sys.stderr)
        sys.exit(1)
    except requests.exceptions.Timeout:
        print("Error: FRED API request timed out.", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError:
        print("Error: Invalid response from FRED API.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
