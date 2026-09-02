#!/usr/bin/env python3
"""Fetch historical stock prices, detect significant moves, and compute technical indicators using yfinance."""

import argparse
import sys

import numpy as np
import yfinance as yf


def compute_sma(series, window):
    return series.rolling(window=window, min_periods=1).mean()


def compute_ema(series, span):
    return series.ewm(span=span, adjust=False).mean()


def compute_rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    # Use EWM for Wilder's smoothing (equivalent, works with any length)
    avg_gain = gain.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def compute_macd(series, fast=12, slow=26, signal=9):
    ema_fast = compute_ema(series, fast)
    ema_slow = compute_ema(series, slow)
    macd_line = ema_fast - ema_slow
    signal_line = compute_ema(macd_line, signal)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def compute_bollinger(series, window=20, num_std=2):
    sma = compute_sma(series, window)
    std = series.rolling(window=window, min_periods=1).std()
    upper = sma + num_std * std
    lower = sma - num_std * std
    return upper, lower, sma


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("symbol")
    parser.add_argument("--period", default="1mo")
    parser.add_argument("--threshold", type=float, default=None)
    parser.add_argument("--indicators", action="store_true",
                        help="Compute technical indicators (SMA, RSI, MACD, Bollinger Bands)")
    parser.add_argument("--pretty", action="store_true", help="Human-readable formatted output")
    args = parser.parse_args()

    ticker = yf.Ticker(args.symbol)
    df = ticker.history(period=args.period)

    if df.empty:
        print(f"ERROR: No price data found for {args.symbol}")
        sys.exit(1)

    df.columns = [c.lower() for c in df.columns]
    df.index = df.index.strftime("%Y-%m-%d")
    df.index.name = "date"

    print(f"=== PRICE DATA: {args.symbol} (period={args.period}) ===")
    cols = ["open", "high", "low", "close", "volume"]
    if args.pretty:
        out = df[cols].copy()
        for c in ["open", "high", "low", "close"]:
            out[c] = out[c].map(lambda x: f"${x:,.2f}")
        out["volume"] = out["volume"].map(lambda x: f"{x:,.0f}")
        print(out.to_string())
    else:
        print(df[cols].to_string())

    if args.threshold is not None:
        df["pct_change"] = df["close"].pct_change() * 100
        signals = df[df["pct_change"].abs() >= args.threshold]

        print(f"\n=== SIGNIFICANT MOVES (threshold={args.threshold}%) ===")
        if signals.empty:
            print("No significant moves detected.")
        elif args.pretty:
            for date, row in signals.iterrows():
                direction = "\u2191" if row["pct_change"] > 0 else "\u2193"
                print(f"  {date}  {direction} {row['pct_change']:+.2f}%  (close=${row['close']:,.2f})")
        else:
            print(signals[["close", "pct_change"]].to_string())

    if args.indicators:
        close = df["close"]
        volume = df["volume"]

        # Moving Averages
        df["sma_20"] = compute_sma(close, 20)
        df["sma_50"] = compute_sma(close, 50)
        df["sma_200"] = compute_sma(close, 200)
        df["vol_sma_20"] = compute_sma(volume, 20)

        # RSI
        df["rsi_14"] = compute_rsi(close, 14)

        # MACD
        macd_line, signal_line, histogram = compute_macd(close)
        df["macd"] = macd_line
        df["macd_signal"] = signal_line
        df["macd_hist"] = histogram

        # Bollinger Bands
        bb_upper, bb_lower, bb_mid = compute_bollinger(close)
        df["bb_upper"] = bb_upper
        df["bb_lower"] = bb_lower

        # Output indicators
        indicator_cols = ["close", "sma_20", "sma_50", "sma_200", "rsi_14",
                          "macd", "macd_signal", "macd_hist", "bb_upper", "bb_lower"]

        print(f"\n=== TECHNICAL INDICATORS: {args.symbol} ===")
        if args.pretty:
            out = df[indicator_cols].copy()
            for c in ["close", "sma_20", "sma_50", "sma_200", "bb_upper", "bb_lower"]:
                out[c] = out[c].map(lambda x: f"${x:,.2f}" if not np.isnan(x) else "N/A")
            for c in ["macd", "macd_signal", "macd_hist"]:
                out[c] = out[c].map(lambda x: f"{x:,.4f}" if not np.isnan(x) else "N/A")
            out["rsi_14"] = out["rsi_14"].map(lambda x: f"{x:.1f}" if not np.isnan(x) else "N/A")
            print(out.tail(20).to_string())
        else:
            print(df[indicator_cols].to_string())

        # Signal summary (latest values)
        latest = df.iloc[-1]
        print(f"\n=== SIGNAL SUMMARY (latest) ===")
        print(f"Close: ${latest['close']:,.2f}")
        print(f"SMA 20: ${latest['sma_20']:,.2f}  {'ABOVE' if latest['close'] > latest['sma_20'] else 'BELOW'}")
        if not np.isnan(latest.get("sma_50", np.nan)):
            print(f"SMA 50: ${latest['sma_50']:,.2f}  {'ABOVE' if latest['close'] > latest['sma_50'] else 'BELOW'}")
        if not np.isnan(latest.get("sma_200", np.nan)):
            print(f"SMA 200: ${latest['sma_200']:,.2f}  {'ABOVE' if latest['close'] > latest['sma_200'] else 'BELOW'}")
        rsi = latest["rsi_14"]
        if not np.isnan(rsi):
            rsi_signal = "OVERBOUGHT" if rsi > 70 else "OVERSOLD" if rsi < 30 else "NEUTRAL"
            print(f"RSI(14): {rsi:.1f}  {rsi_signal}")
        macd_val = latest["macd"]
        macd_sig = latest["macd_signal"]
        if not np.isnan(macd_val) and not np.isnan(macd_sig):
            macd_cross = "BULLISH" if macd_val > macd_sig else "BEARISH"
            print(f"MACD: {macd_val:,.4f}  Signal: {macd_sig:,.4f}  {macd_cross}")
        bb_pos = "ABOVE UPPER" if latest["close"] > latest["bb_upper"] else \
                 "BELOW LOWER" if latest["close"] < latest["bb_lower"] else "WITHIN BANDS"
        print(f"Bollinger: {bb_pos} (Upper=${latest['bb_upper']:,.2f} Lower=${latest['bb_lower']:,.2f})")


if __name__ == "__main__":
    main()
