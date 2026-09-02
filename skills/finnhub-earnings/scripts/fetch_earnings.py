#!/usr/bin/env python3
"""Fetch earnings surprises and calendar from Finnhub API."""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://finnhub.io/api/v1"


def get_api_key():
    key = os.environ.get("FINNHUB_API_KEY")
    if not key:
        print(
            "Error: FINNHUB_API_KEY environment variable is not set.\n"
            "Register for a free API key at: https://finnhub.io/register\n"
            "Then set it in your .env file or environment:\n"
            "  export FINNHUB_API_KEY=your_key_here",
            file=sys.stderr,
        )
        sys.exit(1)
    return key


def handle_http_errors(resp):
    if resp.status_code in (401, 403):
        print(
            "Error: Invalid or unauthorized API key.\n"
            "Check your FINNHUB_API_KEY or register at: https://finnhub.io/register",
            file=sys.stderr,
        )
        sys.exit(1)
    if resp.status_code == 429:
        print(
            "Error: Rate limit exceeded. Finnhub free tier allows 60 calls/minute.\n"
            "Wait a moment and try again, or upgrade your plan at https://finnhub.io",
            file=sys.stderr,
        )
        sys.exit(1)
    resp.raise_for_status()


def fetch_surprises(symbol, limit, token):
    resp = requests.get(
        f"{BASE_URL}/stock/earnings",
        params={"symbol": symbol, "limit": limit, "token": token},
        timeout=15,
    )
    handle_http_errors(resp)
    data = resp.json()
    if not isinstance(data, list):
        return []
    return data


def fetch_calendar(symbol, from_date, to_date, token):
    resp = requests.get(
        f"{BASE_URL}/calendar/earnings",
        params={"symbol": symbol, "from": from_date, "to": to_date, "token": token},
        timeout=15,
    )
    handle_http_errors(resp)
    data = resp.json()
    if isinstance(data, dict) and "earningsCalendar" in data:
        return data["earningsCalendar"]
    return []


def fmt(val, default="N/A"):
    if val is None:
        return default
    return str(val)


def print_surprises_raw(data):
    print("period|actual|estimate|surprise|surprisePercent")
    for d in data:
        print(
            f"{fmt(d.get('period'))}|"
            f"{fmt(d.get('actual'))}|"
            f"{fmt(d.get('estimate'))}|"
            f"{fmt(d.get('surprise'))}|"
            f"{fmt(d.get('surprisePercent'))}"
        )


def print_calendar_raw(data):
    print("date|hour|epsActual|epsEstimate|revenueActual|revenueEstimate")
    for d in data:
        print(
            f"{fmt(d.get('date'))}|"
            f"{fmt(d.get('hour'))}|"
            f"{fmt(d.get('epsActual'))}|"
            f"{fmt(d.get('epsEstimate'))}|"
            f"{fmt(d.get('revenueActual'))}|"
            f"{fmt(d.get('revenueEstimate'))}"
        )


def beat_miss_indicator(surprise):
    if surprise is None:
        return "  "
    if surprise > 0:
        return "BEAT"
    elif surprise < 0:
        return "MISS"
    return "MET "


def print_surprises_pretty(data, symbol):
    if not data:
        print(f"No earnings surprise data found for {symbol}.")
        return
    print(f"=== Earnings Surprises: {symbol} ===\n")
    print(f"{'Period':<12} {'Actual':>8} {'Estimate':>10} {'Surprise':>10} {'Surprise%':>10}  Result")
    print("-" * 72)
    for d in data:
        period = fmt(d.get("period"))
        actual = fmt(d.get("actual"))
        estimate = fmt(d.get("estimate"))
        surprise = d.get("surprise")
        surprise_pct = d.get("surprisePercent")
        indicator = beat_miss_indicator(surprise)
        print(
            f"{period:<12} {actual:>8} {estimate:>10} "
            f"{fmt(surprise):>10} {fmt(surprise_pct):>9}%  {indicator}"
        )
    print()


def print_calendar_pretty(data, symbol):
    if not data:
        print(f"No earnings calendar data found for {symbol}.")
        return
    print(f"=== Earnings Calendar: {symbol} ===\n")
    print(f"{'Date':<12} {'Hour':<6} {'EPS Act':>8} {'EPS Est':>8} {'Rev Actual':>14} {'Rev Estimate':>14}")
    print("-" * 72)
    for d in data:
        date = fmt(d.get("date"))
        hour = fmt(d.get("hour"), "")
        eps_actual = fmt(d.get("epsActual"))
        eps_est = fmt(d.get("epsEstimate"))
        rev_actual = d.get("revenueActual")
        rev_est = d.get("revenueEstimate")
        rev_actual_str = f"{rev_actual:,.0f}" if rev_actual is not None else "N/A"
        rev_est_str = f"{rev_est:,.0f}" if rev_est is not None else "N/A"
        print(
            f"{date:<12} {hour:<6} {eps_actual:>8} {eps_est:>8} {rev_actual_str:>14} {rev_est_str:>14}"
        )
    print()


def main():
    parser = argparse.ArgumentParser(description="Fetch earnings data from Finnhub")
    parser.add_argument("SYMBOL", help="Stock ticker symbol")
    parser.add_argument(
        "--section",
        default="all",
        choices=["surprises", "calendar", "all"],
        help="Data section to fetch (default: all)",
    )
    parser.add_argument(
        "--limit", type=int, default=4, help="Number of quarters for surprises (default: 4)"
    )
    parser.add_argument("--pretty", action="store_true", help="Human-readable output")
    today = datetime.now().strftime("%Y-%m-%d")
    ninety_days_later = (datetime.now() + timedelta(days=90)).strftime("%Y-%m-%d")
    parser.add_argument(
        "--from", dest="from_date", default=today, help="Calendar start date YYYY-MM-DD (default: today)"
    )
    parser.add_argument(
        "--to", dest="to_date", default=ninety_days_later, help="Calendar end date YYYY-MM-DD (default: 90 days from now)"
    )

    args = parser.parse_args()
    symbol = args.SYMBOL.upper()
    token = get_api_key()

    try:
        if args.section in ("surprises", "all"):
            surprises = fetch_surprises(symbol, args.limit, token)
        else:
            surprises = None

        if args.section in ("calendar", "all"):
            calendar = fetch_calendar(symbol, args.from_date, args.to_date, token)
        else:
            calendar = None
    except requests.exceptions.RequestException as e:
        print(f"Error: Network request failed: {e}", file=sys.stderr)
        sys.exit(1)

    if surprises is not None:
        if not surprises and args.section == "surprises":
            print(
                f"No earnings surprise data found for {symbol}. "
                f"Check that the symbol is valid.",
                file=sys.stderr,
            )
        elif args.pretty:
            print_surprises_pretty(surprises, symbol)
        else:
            print_surprises_raw(surprises)

    if calendar is not None:
        if not calendar and args.section == "calendar":
            print(
                f"No earnings calendar data found for {symbol}. "
                f"Check that the symbol is valid.",
                file=sys.stderr,
            )
        elif args.pretty:
            print_calendar_pretty(calendar, symbol)
        else:
            print_calendar_raw(calendar)


if __name__ == "__main__":
    main()
