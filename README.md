# grok-builder-tools

Small, dependency-free developer tools for market-data workflows and LLM
cost tracking. Python 3 standard library only — clone and run, nothing to
install.

Built while running a multi-bot research setup where several LLM agents
share market-data pipelines and one API budget; these are the generic,
reusable pieces extracted from that workflow. All sample data is fictional.

## Tools

### watchlist-alert
Evaluate a CSV watchlist (`symbol,direction,trigger,invalidate`) against a
price snapshot and report `TRIGGERED` / `KILLED` / `WAITING` / `NO_DATA`
per row. Reports price levels only; no trading advice.

```bash
cd watchlist-alert
python3 watchlist_alert.py watchlist.example.csv snapshot.example.csv
```

### kline-resample
Resample 1-minute OHLCV CSV bars to 15m / 30m / 1h / 2h with boundary-floor
bucketing (open=first, high=max, low=min, close=last, volume=sum).

```bash
cd kline-resample
python3 kline_resample.py bars_1m.example.csv --timeframe 15m
```

### llm-token-cost
Estimate LLM API costs from token usage, single call or CSV batch. Prices
are parameters, so it works with any provider's current rates (e.g. the
Grok API): pass `--input-price` / `--output-price` per 1M tokens.

```bash
cd llm-token-cost
python3 llm_token_cost.py --csv usage.example.csv \
    --input-price 3.0 --output-price 15.0
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT
