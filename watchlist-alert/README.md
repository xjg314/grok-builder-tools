# watchlist-alert

Evaluate a CSV watchlist against a price snapshot and report which levels
have been reached. A small, dependency-free alerting framework for
market-data workflows. It reports price levels only — no trading advice.

## Input

Watchlist CSV (`symbol,direction,trigger,invalidate`), direction is
`long` or `short`:

```csv
symbol,direction,trigger,invalidate
DEMO_COPPER,long,70000,68000
DEMO_OIL,short,520,545
```

Snapshot CSV (`symbol,price`):

```csv
symbol,price
DEMO_COPPER,70125
DEMO_OIL,531
```

## Usage

```bash
python3 watchlist_alert.py watchlist.example.csv snapshot.example.csv
python3 watchlist_alert.py watchlist.example.csv snapshot.example.csv --json
```

## Status rules

| status      | long                       | short                      |
|-------------|----------------------------|----------------------------|
| TRIGGERED   | price >= trigger           | price <= trigger           |
| KILLED      | price <= invalidate        | price >= invalidate        |
| WAITING     | between the two levels     | between the two levels     |
| NO_DATA     | symbol missing in snapshot | symbol missing in snapshot |

Invalidation is checked first, so a level that is both crossed reports
KILLED. Sample symbols are fictional demo data.
