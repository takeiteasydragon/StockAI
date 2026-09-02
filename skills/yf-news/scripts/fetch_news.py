#!/usr/bin/env python3
"""Fetch company news from Yahoo Finance via yfinance."""

import argparse
import sys

import yfinance as yf


def extract_article(item):
    """Extract article fields from yfinance news item (handles nested 'content' structure)."""
    # yfinance >= 0.2.x nests data under 'content'
    content = item.get("content", item)
    title = content.get("title", "No title")
    pub_date = content.get("pubDate") or content.get("displayTime") or ""
    provider = content.get("provider", {})
    if isinstance(provider, dict):
        source = provider.get("displayName", "Unknown")
    else:
        source = str(provider) or "Unknown"
    summary = content.get("summary", "") or ""
    # Get URL from canonicalUrl or clickThroughUrl
    url = ""
    for url_key in ("canonicalUrl", "clickThroughUrl"):
        url_obj = content.get(url_key, {})
        if isinstance(url_obj, dict) and url_obj.get("url"):
            url = url_obj["url"]
            break
        elif isinstance(url_obj, str) and url_obj:
            url = url_obj
            break
    # Fallback to top-level link
    if not url:
        url = item.get("link", "")
    return {
        "title": title,
        "source": source,
        "date": pub_date,
        "summary": summary,
        "url": url,
    }


def print_pretty(articles):
    if not articles:
        print("No news articles found.")
        return
    for i, a in enumerate(articles, 1):
        date_str = a["date"][:16].replace("T", " ") if a["date"] else "unknown"
        print(f"[{i}] {date_str}  ({a['source']})")
        print(f"    {a['title']}")
        if a["summary"]:
            print(f"    {a['summary'][:300]}")
        if a["url"]:
            print(f"    {a['url']}")
        print()


def print_raw(articles):
    for a in articles:
        date_str = a["date"][:16].replace("T", " ") if a["date"] else "unknown"
        summary = a["summary"][:200] if a["summary"] else ""
        print(
            f"date:{date_str}|source:{a['source']}|headline:{a['title']}"
            f"|summary:{summary}|url:{a['url']}"
        )


def main():
    parser = argparse.ArgumentParser(description="Fetch company news from Yahoo Finance")
    parser.add_argument("SYMBOL", help="Stock ticker symbol")
    parser.add_argument("--limit", type=int, default=10, help="Max articles (default: 10)")
    parser.add_argument("--pretty", action="store_true", help="Human-readable output")

    args = parser.parse_args()
    symbol = args.SYMBOL.upper()

    try:
        ticker = yf.Ticker(symbol)
        raw_news = ticker.news
    except Exception as e:
        print(f"Error fetching news for {symbol}: {e}", file=sys.stderr)
        sys.exit(1)

    if not raw_news:
        print(f"No news articles found for {symbol}.", file=sys.stderr)
        sys.exit(0)

    articles = [extract_article(item) for item in raw_news[: args.limit]]

    if args.pretty:
        print_pretty(articles)
    else:
        print_raw(articles)


if __name__ == "__main__":
    main()
