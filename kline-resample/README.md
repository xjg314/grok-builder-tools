# kline-resample

Resample 1-minute OHLCV bars to 15m / 30m / 1h / 2h. Zero dependencies,
standard library only.

## Input

```csv
timestamp,open,high,low,close,volume
2026-01-05T09:00:00,100.00,100.20,99.88,100.05,1000
```

Timestamps are ISO format, naive local time. Bars are bucketed by flooring
to the timeframe boundary (a 09:07 bar goes into the 09:00 bucket at 15m).
Aggregation: open = first, high = max, low = min, close = last,
volume = sum.

## Usage

```bash
python3 kline_resample.py bars_1m.example.csv --timeframe 15m
python3 kline_resample.py bars_1m.example.csv --timeframe 1h -o bars_1h.csv
```

The bundled example is synthetic demo data (45 one-minute bars).
