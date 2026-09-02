#!/usr/bin/env python3
"""Fetch SEC EDGAR filings (8-K, 10-K, 10-Q) using edgartools."""

import argparse
import json
import os
import sys
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()


def setup_identity():
    """Set EDGAR identity from environment variable."""
    identity = os.environ.get("EDGAR_IDENTITY")
    if not identity:
        print(
            "ERROR: EDGAR_IDENTITY environment variable is not set.\n"
            "The SEC requires a valid email address as User-Agent for EDGAR API access.\n"
            "Set it with: export EDGAR_IDENTITY=\"your.name@example.com\"\n"
            "Or add to your .env file: EDGAR_IDENTITY=your.name@example.com",
            file=sys.stderr,
        )
        sys.exit(1)

    from edgar import set_identity
    set_identity(identity)
    return identity


def parse_date_arg(date_str):
    """Parse date argument into (start_date, end_date) tuple."""
    if not date_str:
        return None, None
    if ":" in date_str:
        parts = date_str.split(":", 1)
        return parts[0], parts[1]
    return date_str, None


def get_filings(symbol, form, date_start, date_end):
    """Fetch filings for a company, optionally filtered by form and date."""
    from edgar import Company

    company = Company(symbol)
    kwargs = {}
    if form and form != "all":
        kwargs["form"] = form

    filings = company.get_filings(**kwargs)

    # Apply date filtering
    if date_start:
        filings = filings.filter(date=f"{date_start}:")
    if date_end:
        # If we already filtered by start, re-filter with range
        if date_start:
            filings = company.get_filings(**kwargs).filter(date=f"{date_start}:{date_end}")
        else:
            filings = filings.filter(date=f":{date_end}")

    return filings


def do_list(filings, count, pretty):
    """List filing metadata."""
    results = []
    for i, filing in enumerate(filings):
        if i >= count:
            break
        entry = {
            "date": str(filing.filing_date),
            "form": filing.form,
            "description": getattr(filing, "description", "") or "",
            "accession_number": filing.accession_no,
        }
        results.append(entry)

    if not results:
        print("No filings found.")
        return

    if pretty:
        print(f"{'Date':<12} {'Form':<8} {'Description':<60} {'Accession Number'}")
        print("-" * 110)
        for r in results:
            desc = r["description"][:57] + "..." if len(r["description"]) > 60 else r["description"]
            print(f"{r['date']:<12} {r['form']:<8} {desc:<60} {r['accession_number']}")
        print(f"\nShowing {len(results)} filing(s).")
    else:
        print(json.dumps(results, indent=2))


def do_detail(filings, form, pretty):
    """Show detail of the latest filing."""
    try:
        filing = filings[0]
    except (IndexError, StopIteration):
        print("No filings found.")
        return

    header = {
        "date": str(filing.filing_date),
        "form": filing.form,
        "description": getattr(filing, "description", "") or "",
        "accession_number": filing.accession_no,
        "company": getattr(filing, "company", "") or "",
    }

    actual_form = filing.form
    if actual_form in ("8-K", "8-K/A"):
        _detail_8k(filing, header, pretty)
    elif actual_form in ("10-K", "10-K/A", "10-Q", "10-Q/A"):
        _detail_10k_10q(filing, header, pretty)
    else:
        _detail_generic(filing, header, pretty)


def _detail_8k(filing, header, pretty):
    """Extract 8-K items with truncated text."""
    if pretty:
        print(f"=== 8-K Filing: {header['date']} ===")
        print(f"Description: {header['description']}")
        print(f"Accession: {header['accession_number']}")
        print()
    else:
        output = {"header": header, "items": []}

    try:
        obj = filing.obj()
        items = []
        # Try to iterate items from the 8-K object
        if hasattr(obj, "items") and obj.items:
            for item in obj.items:
                item_name = str(getattr(item, "name", "")) or str(getattr(item, "item", "Unknown"))
                item_text = str(getattr(item, "text", "")) or ""
                if len(item_text) > 2000:
                    item_text = item_text[:2000] + "... [truncated]"
                items.append({"item": item_name, "text": item_text})
        if not items:
            # Fallback: try to get text directly
            text = str(obj) if obj else ""
            if len(text) > 2000:
                text = text[:2000] + "... [truncated]"
            items.append({"item": "Full Content", "text": text})
    except Exception as e:
        items = [{"item": "Error", "text": f"Could not parse 8-K content: {e}"}]

    if pretty:
        for item in items:
            print(f"--- {item['item']} ---")
            print(item["text"])
            print()
    else:
        output = {"header": header, "items": items}
        print(json.dumps(output, indent=2))


def _detail_10k_10q(filing, header, pretty):
    """Show 10-K/10-Q metadata and section headers (full text too large)."""
    sections = []
    try:
        obj = filing.obj()
        # Try to get section/exhibit info
        if hasattr(obj, "sections"):
            for sec in obj.sections:
                sections.append(str(sec))
        elif hasattr(obj, "items") and obj.items:
            for item in obj.items:
                sections.append(str(getattr(item, "name", item)))
        # Try exhibits
        exhibits = []
        if hasattr(obj, "exhibits"):
            for ex in obj.exhibits:
                exhibits.append(str(ex))
    except Exception:
        pass

    if pretty:
        form_type = header["form"]
        print(f"=== {form_type} Filing: {header['date']} ===")
        print(f"Description: {header['description']}")
        print(f"Accession: {header['accession_number']}")
        if sections:
            print(f"\nSections ({len(sections)}):")
            for s in sections:
                print(f"  - {s}")
        if exhibits:
            print(f"\nExhibits ({len(exhibits)}):")
            for e in exhibits:
                print(f"  - {e}")
        if not sections and not exhibits:
            print("\n(No structured sections available; use EDGAR viewer for full text.)")
    else:
        output = {
            "header": header,
            "sections": sections if sections else [],
            "note": "Full text omitted (too large). Use EDGAR viewer for complete content.",
        }
        if exhibits:
            output["exhibits"] = exhibits
        print(json.dumps(output, indent=2))


def _detail_generic(filing, header, pretty):
    """Generic detail for other form types."""
    if pretty:
        print(f"=== {header['form']} Filing: {header['date']} ===")
        print(f"Description: {header['description']}")
        print(f"Accession: {header['accession_number']}")
    else:
        print(json.dumps({"header": header}, indent=2))


def do_search(symbol, query, form, date_start, date_end, count, pretty):
    """Full-text search via EDGAR EFTS API."""
    import urllib.parse
    import urllib.request

    if not query:
        print("ERROR: --query is required for search mode.", file=sys.stderr)
        sys.exit(1)

    # Build EFTS search URL
    # First get the company CIK for filtering
    from edgar import Company
    company = Company(symbol)
    cik = str(getattr(company, "cik", ""))

    params = {
        "q": query,
        "dateRange": "custom",
    }
    if form and form != "all":
        params["forms"] = form
    if cik:
        params["entityName"] = symbol
    if date_start:
        params["startdt"] = date_start
    if date_end:
        params["enddt"] = date_end

    url = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(params)

    identity = os.environ.get("EDGAR_IDENTITY", "anonymous@example.com")
    req = urllib.request.Request(url, headers={"User-Agent": identity})

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
    except Exception:
        # Fallback: use the standard EDGAR full-text search endpoint
        params_ft = {"q": f'"{query}"', "forms": form if form and form != "all" else ""}
        if date_start:
            params_ft["dateRange"] = "custom"
            params_ft["startdt"] = date_start
        if date_end:
            params_ft["enddt"] = date_end
        if cik:
            params_ft["entityName"] = symbol

        url_ft = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(
            {k: v for k, v in params_ft.items() if v}
        )
        req_ft = urllib.request.Request(url_ft, headers={"User-Agent": identity})
        try:
            with urllib.request.urlopen(req_ft, timeout=30) as resp:
                data = json.loads(resp.read().decode())
        except Exception as e:
            print(f"ERROR: EDGAR search failed: {e}", file=sys.stderr)
            sys.exit(1)

    hits = data.get("hits", {}).get("hits", [])
    if not hits:
        print(f"No results found for query '{query}'.")
        return

    results = []
    for hit in hits[:count]:
        source = hit.get("_source", {})
        results.append({
            "date": source.get("file_date", ""),
            "form": source.get("form_type", ""),
            "company": source.get("entity_name", ""),
            "description": source.get("display_names", [""])[0] if source.get("display_names") else "",
            "accession_number": source.get("file_num", ""),
        })

    if pretty:
        print(f"Search results for '{query}' ({len(results)} hits):\n")
        print(f"{'Date':<12} {'Form':<8} {'Company':<30} {'Description'}")
        print("-" * 90)
        for r in results:
            company_name = r["company"][:27] + "..." if len(r["company"]) > 30 else r["company"]
            print(f"{r['date']:<12} {r['form']:<8} {company_name:<30} {r['description']}")
    else:
        print(json.dumps(results, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Fetch SEC EDGAR filings.")
    parser.add_argument("symbol", help="Stock ticker symbol (e.g., TSLA, AAPL)")
    parser.add_argument(
        "--form", default="8-K", choices=["8-K", "10-K", "10-Q", "all"],
        help="Filing form type (default: 8-K)",
    )
    parser.add_argument(
        "--section", default="list", choices=["list", "detail", "search"],
        help="Output mode (default: list)",
    )
    parser.add_argument(
        "--count", type=int, default=10,
        help="Number of filings in list mode (default: 10)",
    )
    parser.add_argument(
        "--date",
        help="Date filter: YYYY-MM-DD (on or after) or YYYY-MM-DD:YYYY-MM-DD (range)",
    )
    parser.add_argument("--query", help="Search term for --section search")
    parser.add_argument("--pretty", action="store_true", help="Human-readable formatted output")

    args = parser.parse_args()

    setup_identity()

    date_start, date_end = parse_date_arg(args.date)

    try:
        if args.section == "search":
            do_search(args.symbol, args.query, args.form, date_start, date_end, args.count, args.pretty)
        else:
            filings = get_filings(args.symbol, args.form, date_start, date_end)
            if args.section == "list":
                do_list(filings, args.count, args.pretty)
            elif args.section == "detail":
                do_detail(filings, args.form, args.pretty)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
