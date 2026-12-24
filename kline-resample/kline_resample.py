#!/usr/bin/env python3
"""kline-resample: resample 1-minute OHLCV bars to a larger timeframe.

Input CSV columns:
    timestamp,open,high,low,close,volume
with ISO timestamps like 2026-01-05T09:00:00 (naive local time).

Supported target timeframes: 15m, 30m, 1h, 2h. Bars are bucketed by
flooring the timestamp to the timeframe boundary, so a 09:07 bar lands in
the 09:00 bucket for 15m. Output OHLCV is first/max/min/last/sum.

Usage:
    python3 kline_resample.py bars_1m.csv --timeframe 15m [-o out.csv]
"""

import argparse
import csv
import sys
from datetime import datetime, timedelta

TIMEFRAMES = {"15m": 15, "30m": 30, "1h": 60, "2h": 120}


def bucket_start(ts, minutes):
    midnight = ts.replace(hour=0, minute=0, second=0, microsecond=0)
    offset = int((ts - midnight).total_seconds() // 60)
    return midnight + timedelta(minutes=(offset // minutes) * minutes)


def load_bars(path):
    bars = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            bars.append(
                {
                    "timestamp": datetime.fromisoformat(row["timestamp"].strip()),
                    "open": float(row["open"]),
                    "high": float(row["high"]),
                    "low": float(row["low"]),
                    "close": float(row["close"]),
                    "volume": float(row["volume"]),
                }
            )
    bars.sort(key=lambda b: b["timestamp"])
    return bars


def resample(bars, minutes):
    buckets = {}
    order = []
    for bar in bars:
        start = bucket_start(bar["timestamp"], minutes)
        if start not in buckets:
            buckets[start] = {
                "timestamp": start,
                "open": bar["open"],
                "high": bar["high"],
                "low": bar["low"],
                "close": bar["close"],
                "volume": bar["volume"],
            }
            order.append(start)
        else:
            agg = buckets[start]
            agg["high"] = max(agg["high"], bar["high"])
            agg["low"] = min(agg["low"], bar["low"])
            agg["close"] = bar["close"]
            agg["volume"] += bar["volume"]
    return [buckets[s] for s in order]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="1-minute OHLCV CSV path")
    parser.add_argument(
        "--timeframe", choices=sorted(TIMEFRAMES), default="15m",
        help="target timeframe (default 15m)",
    )
    parser.add_argument("-o", "--output", help="output CSV path (default stdout)")
    args = parser.parse_args(argv)

    result = resample(load_bars(args.input), TIMEFRAMES[args.timeframe])
    out = open(args.output, "w", newline="", encoding="utf-8") if args.output else sys.stdout
    try:
        writer = csv.writer(out)
        writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
        for b in result:
            writer.writerow(
                [
                    b["timestamp"].isoformat(),
                    f"{b['open']:.4f}".rstrip("0").rstrip("."),
                    f"{b['high']:.4f}".rstrip("0").rstrip("."),
                    f"{b['low']:.4f}".rstrip("0").rstrip("."),
                    f"{b['close']:.4f}".rstrip("0").rstrip("."),
                    f"{b['volume']:.0f}",
                ]
            )
    finally:
        if args.output:
            out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
