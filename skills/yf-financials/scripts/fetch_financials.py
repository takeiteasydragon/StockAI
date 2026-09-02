#!/usr/bin/env python3
"""Fetch financial statements (income, balance sheet, cash flow) using yfinance."""

import argparse
import pandas as pd
import yfinance as yf


def print_statement(title: str, df, pretty: bool) -> None:
    print(f"=== {title} ===")
    if df is None or df.empty:
        print("No data available.")
        print()
        return
    df = df.copy()
    df.columns = [c.strftime("%Y-%m-%d") if hasattr(c, "strftime") else str(c) for c in df.columns]
    if pretty:
        df = df.map(lambda x: f"{x:,.0f}" if isinstance(x, (int, float)) and pd.notna(x) else str(x))
    print(df.to_string())
    print()


def get_row_val(df, row_name, col_idx=0):
    """Safely extract a value from a DataFrame by row name and column index."""
    if df is None or df.empty or row_name not in df.index:
        return None
    val = df.iloc[df.index.get_loc(row_name), col_idx]
    if pd.isna(val):
        return None
    return float(val)


def fmt_dollar(val):
    if val is None:
        return "N/A"
    if abs(val) >= 1e9:
        return f"${val / 1e9:,.2f}B"
    if abs(val) >= 1e6:
        return f"${val / 1e6:,.1f}M"
    return f"${val:,.0f}"


def print_runway(ticker, pretty: bool) -> None:
    """Calculate and print cash runway analysis from quarterly data."""
    print("=== CASH RUNWAY ANALYSIS ===")

    bs = ticker.quarterly_balance_sheet
    cf = ticker.quarterly_cash_flow

    if bs is None or bs.empty or cf is None or cf.empty:
        print("Insufficient data for runway analysis.")
        print()
        return

    # Current cash position (most recent quarter)
    cash = get_row_val(bs, "Cash And Cash Equivalents")
    if cash is None:
        cash = get_row_val(bs, "Cash Cash Equivalents And Short Term Investments")

    # Get last 4 quarters of cash flow data
    num_quarters = min(4, cf.shape[1])
    ocf_quarters = []
    fcf_quarters = []
    for i in range(num_quarters):
        ocf = get_row_val(cf, "Operating Cash Flow", i)
        fcf = get_row_val(cf, "Free Cash Flow", i)
        if ocf is not None:
            ocf_quarters.append(ocf)
        if fcf is not None:
            fcf_quarters.append(fcf)

    # Calculate averages
    avg_ocf = sum(ocf_quarters) / len(ocf_quarters) if ocf_quarters else None
    avg_fcf = sum(fcf_quarters) / len(fcf_quarters) if fcf_quarters else None

    # Monthly burn rate (from quarterly FCF)
    monthly_burn = None
    if avg_fcf is not None and avg_fcf < 0:
        monthly_burn = abs(avg_fcf) / 3.0

    # Runway in months
    runway_months = None
    if cash is not None and monthly_burn is not None and monthly_burn > 0:
        runway_months = cash / monthly_burn

    # Total debt
    total_debt = get_row_val(bs, "Current Debt")
    lt_debt = get_row_val(bs, "Long Term Debt")
    if total_debt is not None and lt_debt is not None:
        total_debt = total_debt + lt_debt
    elif lt_debt is not None:
        total_debt = lt_debt

    # Output
    if pretty:
        print(f"Cash on Hand:           {fmt_dollar(cash)}")
        print(f"Total Debt:             {fmt_dollar(total_debt)}")
        print(f"Quarters Analyzed:      {num_quarters}")
        print()
        print(f"Avg Quarterly OCF:      {fmt_dollar(avg_ocf)}")
        print(f"Avg Quarterly FCF:      {fmt_dollar(avg_fcf)}")
        if monthly_burn is not None:
            print(f"Monthly Cash Burn:      {fmt_dollar(-monthly_burn)}")
        else:
            if avg_fcf is not None and avg_fcf >= 0:
                print(f"Monthly Cash Burn:      N/A (company is FCF positive)")
            else:
                print(f"Monthly Cash Burn:      N/A")
        print()
        if avg_fcf is not None and avg_fcf >= 0:
            print(f"Cash Runway:            NOT APPLICABLE (FCF positive)")
            print(f"Dilution Risk:          LOW")
        elif runway_months is not None:
            print(f"Cash Runway:            {runway_months:.0f} months ({runway_months / 12:.1f} years)")
            if runway_months < 12:
                print(f"Dilution Risk:          HIGH (< 12 months runway)")
            elif runway_months < 24:
                print(f"Dilution Risk:          MODERATE (12-24 months runway)")
            else:
                print(f"Dilution Risk:          LOW (> 24 months runway)")
        else:
            print(f"Cash Runway:            N/A (insufficient data)")

        # Quarter-by-quarter detail
        if fcf_quarters:
            print()
            print("Quarter-by-Quarter FCF:")
            for i, fcf in enumerate(fcf_quarters):
                col_date = cf.columns[i].strftime("%Y-%m-%d") if hasattr(cf.columns[i], "strftime") else str(cf.columns[i])
                print(f"  {col_date}:  {fmt_dollar(fcf)}")
    else:
        print(f"cash: {cash}")
        print(f"total_debt: {total_debt}")
        print(f"avg_quarterly_ocf: {avg_ocf}")
        print(f"avg_quarterly_fcf: {avg_fcf}")
        print(f"monthly_burn: {monthly_burn}")
        print(f"runway_months: {runway_months}")

    print()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("symbol")
    parser.add_argument("--statement", default="all",
                        choices=["income", "balance", "cashflow", "runway", "all"])
    parser.add_argument("--freq", default="annual",
                        choices=["annual", "quarterly"])
    parser.add_argument("--pretty", action="store_true", help="Human-readable formatted output")
    args = parser.parse_args()

    ticker = yf.Ticker(args.symbol)
    q = args.freq == "quarterly"

    if args.statement == "runway":
        print_runway(ticker, args.pretty)
        return

    statements = {
        "income": ("INCOME STATEMENT", ticker.quarterly_income_stmt if q else ticker.income_stmt),
        "balance": ("BALANCE SHEET", ticker.quarterly_balance_sheet if q else ticker.balance_sheet),
        "cashflow": ("CASH FLOW", ticker.quarterly_cash_flow if q else ticker.cash_flow),
    }

    targets = {args.statement: statements[args.statement]} if args.statement != "all" else statements
    for title, df in targets.values():
        print_statement(title, df, args.pretty)

    # Also show runway when requesting all statements
    if args.statement == "all":
        print_runway(ticker, args.pretty)


if __name__ == "__main__":
    main()
