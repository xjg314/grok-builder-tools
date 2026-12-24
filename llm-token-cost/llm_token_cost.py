#!/usr/bin/env python3
"""llm-token-cost: estimate LLM API call costs from token usage.

Prices are parameters, not hard-coded claims: pass your provider's current
per-million-token rates (for example from the Grok API pricing page) with
--input-price / --output-price.

Single call:
    python3 llm_token_cost.py --input-tokens 12000 --output-tokens 800 \
        --input-price 3.0 --output-price 15.0

Batch from CSV (columns: label,input_tokens,output_tokens):
    python3 llm_token_cost.py --csv usage.example.csv \
        --input-price 3.0 --output-price 15.0 [--json]
"""

import argparse
import csv
import json
import sys


def call_cost(input_tokens, output_tokens, input_price, output_price):
    """Cost in the same currency as the per-million-token prices."""
    return (input_tokens * input_price + output_tokens * output_price) / 1_000_000


def batch_rows(path, input_price, output_price):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            it, ot = int(row["input_tokens"]), int(row["output_tokens"])
            rows.append(
                {
                    "label": row["label"],
                    "input_tokens": it,
                    "output_tokens": ot,
                    "cost": round(call_cost(it, ot, input_price, output_price), 6),
                }
            )
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input-tokens", type=int, default=0)
    parser.add_argument("--output-tokens", type=int, default=0)
    parser.add_argument("--input-price", type=float, required=True,
                        help="price per 1M input tokens")
    parser.add_argument("--output-price", type=float, required=True,
                        help="price per 1M output tokens")
    parser.add_argument("--csv", help="batch CSV: label,input_tokens,output_tokens")
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args(argv)

    if args.csv:
        rows = batch_rows(args.csv, args.input_price, args.output_price)
        total = round(sum(r["cost"] for r in rows), 6)
        if args.json:
            print(json.dumps({"rows": rows, "total_cost": total}, indent=2))
            return 0
        print(f"{'label':<28} {'in_tok':>10} {'out_tok':>10} {'cost':>12}")
        for r in rows:
            print(f"{r['label']:<28} {r['input_tokens']:>10} "
                  f"{r['output_tokens']:>10} {r['cost']:>12.6f}")
        print(f"{'TOTAL':<28} {sum(r['input_tokens'] for r in rows):>10} "
              f"{sum(r['output_tokens'] for r in rows):>10} {total:>12.6f}")
        return 0

    cost = call_cost(args.input_tokens, args.output_tokens,
                     args.input_price, args.output_price)
    if args.json:
        print(json.dumps({"input_tokens": args.input_tokens,
                          "output_tokens": args.output_tokens,
                          "cost": round(cost, 6)}, indent=2))
    else:
        print(f"input {args.input_tokens} tok, output {args.output_tokens} tok "
              f"-> cost {cost:.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
