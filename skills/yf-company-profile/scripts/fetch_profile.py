#!/usr/bin/env python3
"""Fetch company overview and key financial metrics using yfinance."""

import argparse
import sys
import yfinance as yf


OVERVIEW_KEYS = [
    "longName", "symbol", "sector", "industry", "country",
    "fullTimeEmployees", "website", "exchange", "longBusinessSummary",
]

VALUATION_KEYS = [
    "marketCap", "trailingPE", "forwardPE", "priceToBook",
    "priceToSalesTrailing12Months", "enterpriseToEbitda", "beta",
    "fiftyTwoWeekLow", "fiftyTwoWeekHigh", "fiftyDayAverage", "twoHundredDayAverage",
]

PROFITABILITY_KEYS = [
    "grossMargins", "operatingMargins", "profitMargins",
    "returnOnAssets", "returnOnEquity", "totalRevenue",
    "revenueGrowth", "earningsGrowth", "freeCashflow",
]

RISK_KEYS = [
    "sharesShort", "shortRatio", "shortPercentOfFloat", "sharesShortPriorMonth",
    "totalCash", "totalDebt", "debtToEquity", "currentRatio", "quickRatio",
    "auditRisk", "boardRisk", "compensationRisk", "shareHolderRightsRisk", "overallRisk",
]

GROWTH_KEYS = [
    "revenueGrowth", "earningsGrowth", "epsForward", "forwardPE",
    "totalCash", "totalCashPerShare", "freeCashflow", "operatingCashflow",
    "sharesOutstanding", "floatShares", "heldPercentInsiders", "heldPercentInstitutions",
]

PRETTY_LABELS = {
    "longName": "Name", "symbol": "Symbol", "sector": "Sector",
    "industry": "Industry", "country": "Country",
    "fullTimeEmployees": "Employees", "website": "Website",
    "exchange": "Exchange", "longBusinessSummary": "Summary",
    "marketCap": "Market Cap", "trailingPE": "Trailing P/E",
    "forwardPE": "Forward P/E", "priceToBook": "P/B",
    "priceToSalesTrailing12Months": "P/S", "enterpriseToEbitda": "EV/EBITDA",
    "beta": "Beta", "fiftyTwoWeekLow": "52W Low", "fiftyTwoWeekHigh": "52W High",
    "fiftyDayAverage": "50D Avg", "twoHundredDayAverage": "200D Avg",
    "grossMargins": "Gross Margin", "operatingMargins": "Operating Margin",
    "profitMargins": "Profit Margin", "returnOnAssets": "ROA",
    "returnOnEquity": "ROE", "totalRevenue": "Revenue",
    "revenueGrowth": "Revenue Growth", "earningsGrowth": "Earnings Growth",
    "freeCashflow": "Free Cash Flow",
    # Risk section
    "sharesShort": "Shares Short", "shortRatio": "Short Ratio",
    "shortPercentOfFloat": "Short % of Float", "sharesShortPriorMonth": "Shares Short (Prior Month)",
    "totalCash": "Total Cash", "totalDebt": "Total Debt",
    "debtToEquity": "Debt/Equity", "currentRatio": "Current Ratio", "quickRatio": "Quick Ratio",
    "auditRisk": "Audit Risk (1-10)", "boardRisk": "Board Risk (1-10)",
    "compensationRisk": "Compensation Risk (1-10)",
    "shareHolderRightsRisk": "Shareholder Rights Risk (1-10)", "overallRisk": "Overall Risk (1-10)",
    # Growth section
    "epsForward": "Forward EPS", "totalCashPerShare": "Cash/Share",
    "operatingCashflow": "Operating Cash Flow",
    "sharesOutstanding": "Shares Outstanding", "floatShares": "Float Shares",
    "heldPercentInsiders": "Insider Ownership", "heldPercentInstitutions": "Institutional Ownership",
}

DOLLAR_KEYS = {"marketCap", "totalRevenue", "freeCashflow", "totalCash", "totalDebt",
               "operatingCashflow"}
PERCENT_KEYS = {"grossMargins", "operatingMargins", "profitMargins",
                "returnOnAssets", "returnOnEquity", "revenueGrowth", "earningsGrowth",
                "shortPercentOfFloat", "heldPercentInsiders", "heldPercentInstitutions"}
SHARES_KEYS = {"sharesShort", "sharesShortPriorMonth", "sharesOutstanding", "floatShares"}


def fmt_value(key: str, val, pretty: bool):
    if val is None:
        return "N/A" if pretty else None
    if not pretty:
        return val
    if key in DOLLAR_KEYS:
        return f"${val:,.0f}"
    if key in PERCENT_KEYS:
        return f"{val * 100:.2f}%"
    if key in SHARES_KEYS:
        return f"{val:,.0f}"
    if key == "longBusinessSummary" and len(str(val)) > 500:
        return str(val)[:500] + "..."
    return val


def print_section(title: str, info: dict, keys: list, pretty: bool) -> None:
    print(f"=== {title} ===")
    for k in keys:
        val = fmt_value(k, info.get(k), pretty)
        label = PRETTY_LABELS.get(k, k) if pretty else k
        print(f"{label}: {val}")
    print()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("symbol")
    parser.add_argument("--section", default="all",
                        choices=["overview", "valuation", "profitability", "risk", "growth", "all"])
    parser.add_argument("--pretty", action="store_true", help="Human-readable formatted output")
    args = parser.parse_args()

    info = yf.Ticker(args.symbol).info
    if not info or info.get("quoteType") is None:
        print(f"ERROR: No data found for {args.symbol}")
        sys.exit(1)

    sections = {
        "overview": ("OVERVIEW", OVERVIEW_KEYS),
        "valuation": ("VALUATION", VALUATION_KEYS),
        "profitability": ("PROFITABILITY", PROFITABILITY_KEYS),
        "risk": ("RISK & SHORT INTEREST", RISK_KEYS),
        "growth": ("GROWTH & CASH POSITION", GROWTH_KEYS),
    }

    targets = [sections[args.section]] if args.section != "all" else sections.values()
    for title, keys in targets:
        print_section(title, info, keys, args.pretty)


if __name__ == "__main__":
    main()
