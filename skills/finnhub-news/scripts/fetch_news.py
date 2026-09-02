#!/usr/bin/env python3
"""Fetch company or market news from Finnhub API."""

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


def fetch_company_news(symbol, from_date, to_date, token):
    resp = requests.get(
        f"{BASE_URL}/company-news",
        params={"symbol": symbol, "from": from_date, "to": to_date, "token": token},
        timeout=15,
    )
    handle_http_errors(resp)
    return resp.json()


def fetch_market_news(category, token):
    resp = requests.get(
        f"{BASE_URL}/news",
        params={"category": category, "token": token},
        timeout=15,
    )
    handle_http_errors(resp)
    return resp.json()


def handle_http_errors(resp):
    if resp.status_code == 401 or resp.status_code == 403:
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


def format_timestamp(ts):
    try:
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError, OSError):
        return "unknown"


def print_raw(articles):
    for a in articles:
        dt = format_timestamp(a.get("datetime", 0))
        source = a.get("source", "")
        headline = a.get("headline", "")
        summary = (a.get("summary", "") or "")[:200]
        url = a.get("url", "")
        print(f"date:{dt}|source:{source}|headline:{headline}|summary:{summary}|url:{url}")


def print_pretty(articles):
    if not articles:
        print("No articles found.")
        return
    for i, a in enumerate(articles, 1):
        dt = format_timestamp(a.get("datetime", 0))
        source = a.get("source", "unknown")
        headline = a.get("headline", "No headline")
        summary = a.get("summary", "") or "No summary available."
        url = a.get("url", "")
        print(f"[{i}] {dt}  ({source})")
        print(f"    {headline}")
        print(f"    {summary[:300]}")
        if url:
            print(f"    {url}")
        print()


def main():
    parser = argparse.ArgumentParser(description="Fetch news from Finnhub")
    parser.add_argument("SYMBOL", nargs="?", help="Stock ticker symbol")
    parser.add_argument("--market", action="store_true", help="Fetch general market news")
    parser.add_argument(
        "--category",
        default="general",
        choices=["general", "forex", "crypto", "merger"],
        help="Market news category (default: general)",
    )
    today = datetime.now().strftime("%Y-%m-%d")
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    parser.add_argument("--from", dest="from_date", default=week_ago, help="Start date YYYY-MM-DD")
    parser.add_argument("--to", dest="to_date", default=today, help="End date YYYY-MM-DD")
    parser.add_argument("--limit", type=int, default=10, help="Max articles (default: 10)")
    parser.add_argument("--pretty", action="store_true", help="Human-readable output")

    args = parser.parse_args()

    if not args.market and not args.SYMBOL:
        parser.error("SYMBOL is required unless --market is specified")

    token = get_api_key()

    try:
        if args.market:
            articles = fetch_market_news(args.category, token)
        else:
            articles = fetch_company_news(
                args.SYMBOL.upper(), args.from_date, args.to_date, token
            )
    except requests.exceptions.RequestException as e:
        print(f"Error: Network request failed: {e}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(articles, list):
        print(f"Error: Unexpected response format. No news data returned.", file=sys.stderr)
        if not args.market and articles == []:
            print(f"Check that '{args.SYMBOL}' is a valid ticker symbol.", file=sys.stderr)
        sys.exit(1)

    if not articles:
        symbol_info = f" for {args.SYMBOL.upper()}" if args.SYMBOL else ""
        print(f"No news articles found{symbol_info} in the specified date range.", file=sys.stderr)
        sys.exit(0)

    articles = articles[: args.limit]

    if args.pretty:
        print_pretty(articles)
    else:
        print_raw(articles)


if __name__ == "__main__":
    main()
