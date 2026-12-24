import os
import sys
import unittest
from datetime import datetime

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "watchlist-alert"))
sys.path.insert(0, os.path.join(ROOT, "kline-resample"))
sys.path.insert(0, os.path.join(ROOT, "llm-token-cost"))

import watchlist_alert as wa
import kline_resample as kr
import llm_token_cost as lc


class TestWatchlistAlert(unittest.TestCase):
    def test_long_triggered(self):
        item = {"direction": "long", "trigger": 100, "invalidate": 90}
        self.assertEqual(wa.evaluate(item, 101), "TRIGGERED")

    def test_long_killed(self):
        item = {"direction": "long", "trigger": 100, "invalidate": 90}
        self.assertEqual(wa.evaluate(item, 89), "KILLED")

    def test_short_triggered_and_killed(self):
        item = {"direction": "short", "trigger": 50, "invalidate": 55}
        self.assertEqual(wa.evaluate(item, 49), "TRIGGERED")
        self.assertEqual(wa.evaluate(item, 56), "KILLED")

    def test_waiting_and_no_data(self):
        item = {"direction": "long", "trigger": 100, "invalidate": 90}
        self.assertEqual(wa.evaluate(item, 95), "WAITING")
        self.assertEqual(wa.evaluate(item, None), "NO_DATA")

    def test_example_files(self):
        results = wa.run(
            os.path.join(ROOT, "watchlist-alert", "watchlist.example.csv"),
            os.path.join(ROOT, "watchlist-alert", "snapshot.example.csv"),
        )
        statuses = {r["symbol"]: r["status"] for r in results}
        self.assertEqual(statuses["DEMO_COPPER"], "TRIGGERED")
        self.assertEqual(statuses["DEMO_OIL"], "WAITING")
        self.assertEqual(statuses["DEMO_GOLD"], "KILLED")
        self.assertEqual(statuses["DEMO_SOY"], "NO_DATA")


def bar(minute, o, h, l, c, v):
    return {"timestamp": datetime(2026, 1, 5, 9, minute),
            "open": o, "high": h, "low": l, "close": c, "volume": v}


class TestKlineResample(unittest.TestCase):
    def test_bucket_floor(self):
        self.assertEqual(kr.bucket_start(datetime(2026, 1, 5, 9, 7), 15),
                         datetime(2026, 1, 5, 9, 0))
        self.assertEqual(kr.bucket_start(datetime(2026, 1, 5, 10, 45), 120),
                         datetime(2026, 1, 5, 10, 0))

    def test_aggregate(self):
        bars = [bar(0, 100, 101, 99, 100.5, 10),
                bar(1, 100.5, 102, 100, 101.5, 20),
                bar(16, 101.5, 101.6, 101, 101.2, 5)]
        out = kr.resample(bars, 15)
        self.assertEqual(len(out), 2)
        self.assertEqual(out[0]["open"], 100)
        self.assertEqual(out[0]["high"], 102)
        self.assertEqual(out[0]["low"], 99)
        self.assertEqual(out[0]["close"], 101.5)
        self.assertEqual(out[0]["volume"], 30)

    def test_example_file_15m(self):
        bars = kr.load_bars(os.path.join(ROOT, "kline-resample",
                                         "bars_1m.example.csv"))
        self.assertEqual(len(bars), 45)
        self.assertEqual(len(kr.resample(bars, 15)), 3)
        self.assertEqual(len(kr.resample(bars, 60)), 1)


class TestLlmTokenCost(unittest.TestCase):
    def test_call_cost(self):
        self.assertAlmostEqual(lc.call_cost(1_000_000, 0, 3.0, 15.0), 3.0)
        self.assertAlmostEqual(lc.call_cost(0, 500_000, 3.0, 15.0), 7.5)
        self.assertAlmostEqual(lc.call_cost(12000, 800, 3.0, 15.0), 0.048)

    def test_batch_example(self):
        rows = lc.batch_rows(
            os.path.join(ROOT, "llm-token-cost", "usage.example.csv"), 3.0, 15.0)
        self.assertEqual(len(rows), 3)
        total = sum(r["cost"] for r in rows)
        expected = lc.call_cost(48200 + 12500 + 8600, 3100 + 900 + 2400, 3.0, 15.0)
        self.assertAlmostEqual(total, expected, places=5)


if __name__ == "__main__":
    unittest.main()
