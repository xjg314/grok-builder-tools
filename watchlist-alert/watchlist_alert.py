#!/usr/bin/env python3
"""watchlist-alert: evaluate a CSV watchlist against a price snapshot.

Reads a watchlist CSV with columns:
    symbol,direction,trigger,invalidate
where direction is "long" or "short", and a snapshot CSV with columns:
    symbol,price

For each watchlist row it reports one of:
    TRIGGERED  price reached the trigger level
    KILLED     price reached the invalidation level
    WAITING    neither level reached
    NO_DATA    symbol missing from the snapshot

This is a generic alerting framework for market-data workflows. It reports
price levels only; it does not give trading advice.

Usage:
    python3 watchlist_alert.py watchlist.csv snapshot.csv [--json]
"""

import argparse
import csv
import json
import sys


def load_watchlist(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            direction = row["direction"].strip().lower()
            if direction not in ("long", "short"):
                raise ValueError(f"bad direction {direction!r} for {row['symbol']}")
            rows.append(
                {
                    "symbol": row["symbol"].strip(),
                    "direction": direction,
                    "trigger": float(row["trigger"]),
                    "invalidate": float(row["invalidate"]),
                }
            )
    return rows


def load_snapshot(path):
    prices = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            prices[row["symbol"].strip()] = float(row["price"])
    return prices


def evaluate(item, price):
    """Return the status of one watchlist item at the given price."""
    if price is None:
        return "NO_DATA"
    if item["direction"] == "long":
        if price <= item["invalidate"]:
            return "KILLED"
        if price >= item["trigger"]:
            return "TRIGGERED"
    else:  # short
        if price >= item["invalidate"]:
            return "KILLED"
        if price <= item["trigger"]:
            return "TRIGGERED"
    return "WAITING"


def run(watchlist_path, snapshot_path):
    watchlist = load_watchlist(watchlist_path)
    prices = load_snapshot(snapshot_path)
    results = []
    for item in watchlist:
        price = prices.get(item["symbol"])
        results.append({**item, "price": price, "status": evaluate(item, price)})
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("watchlist", help="watchlist CSV path")
    parser.add_argument("snapshot", help="price snapshot CSV path")
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args(argv)

    results = run(args.watchlist, args.snapshot)
    if args.json:
        print(json.dumps(results, indent=2))
        return 0

    print(f"{'symbol':<12} {'dir':<6} {'price':>10} {'trigger':>10} {'invalid':>10}  status")
    for r in results:
        price = f"{r['price']:.2f}" if r["price"] is not None else "-"
        print(
            f"{r['symbol']:<12} {r['direction']:<6} {price:>10} "
            f"{r['trigger']:>10.2f} {r['invalidate']:>10.2f}  {r['status']}"
        )
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print("\nsummary:", ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
