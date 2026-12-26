#!/usr/bin/env python3
"""Tests for check_payload.py. Run: python3 scripts/test_check_payload.py"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_payload as cp  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def errors_of(body):
    return cp.check(body)[0]


class Payloads(unittest.TestCase):
    def test_minimal_body_is_valid(self):
        self.assertEqual(errors_of({"ticker": "SPY", "action": "buy"}), [])

    def test_entry_with_direction_is_valid(self):
        self.assertEqual(errors_of({"instrument": "SPY", "action": "OPEN", "direction": "LONG"}), [])

    def test_missing_action(self):
        self.assertTrue(any("action is missing" in e for e in errors_of({"ticker": "SPY"})))

    def test_missing_ticker(self):
        self.assertTrue(any("ticker is missing" in e for e in errors_of({"action": "OPEN", "direction": "LONG"})))

    def test_flatten_needs_no_ticker(self):
        self.assertEqual(errors_of({"action": "FLATTEN"}), [])

    def test_bad_direction(self):
        self.assertTrue(errors_of({"ticker": "SPY", "action": "OPEN", "direction": "UP"}))

    def test_limit_needs_a_price(self):
        self.assertTrue(errors_of({"ticker": "SPY", "action": "OPEN", "direction": "LONG", "order_type": "limit"}))
        ok = {"ticker": "SPY", "action": "OPEN", "direction": "LONG", "order_type": "limit", "price": 640.5}
        self.assertEqual(errors_of(ok), [])

    def test_price_must_be_a_number(self):
        self.assertTrue(errors_of({"ticker": "SPY", "action": "buy", "price": "high"}))
        errors, warnings = cp.check({"ticker": "SPY", "action": "buy", "price": "640.5"})
        self.assertEqual((errors, len(warnings)), ([], 1))

    def test_stop_orders_are_refused(self):
        self.assertTrue(errors_of({"ticker": "SPY", "action": "OPEN", "direction": "LONG", "order_type": "stop"}))

    def test_partial_close_needs_allow_trims(self):
        self.assertEqual(errors_of({"ticker": "SPY", "action": "CLOSE", "direction": "LONG", "percent": 50}), [])
        self.assertEqual(errors_of({"ticker": "SPY", "action": "CLOSE", "direction": "LONG", "percent": 100}), [])

    def test_order_duration_is_refused(self):
        self.assertTrue(errors_of({"ticker": "SPY", "action": "buy", "order_duration": "gtc"}))

    def test_five_legs_is_too_many(self):
        leg = {"side": "CALL", "strike": 780, "expiration": "2026-12-31", "action": "buy_to_open"}
        self.assertTrue(any("at most 4" in e for e in errors_of({"ticker": "SPY", "action": "OPEN", "legs": [leg] * 5})))

    def test_legs_must_share_an_expiration(self):
        a = {"side": "CALL", "strike": 780, "expiration": "2026-12-31", "action": "buy_to_open"}
        b = {**a, "expiration": "2027-01-15", "action": "sell_to_open"}
        self.assertTrue(any("one expiration" in e for e in errors_of({"ticker": "SPY", "action": "OPEN", "legs": [a, b]})))

    def test_alert_wrapper_is_read_the_same_way(self):
        self.assertEqual(errors_of({"alert": {"ticker": "SPY", "action": "buy"}}), [])

    def test_stop_and_size_keys_warn_but_do_not_fail(self):
        body = {"ticker": "SPY", "action": "OPEN", "direction": "LONG", "stop_loss": "2%", "quantity": 10}
        errors, warnings = cp.check(body)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 2)

    def test_stop_loss_limit_needs_stop_loss(self):
        self.assertTrue(errors_of({"ticker": "SPY", "action": "OPEN", "direction": "LONG", "stop_loss_limit": 1}))


class Shipped(unittest.TestCase):
    """Every JSON file in the Nyria Paper folders must pass, after TradingView placeholders are filled."""

    def test_every_nyria_paper_json_passes(self):
        files = sorted((ROOT / "examples").glob("*/nyria-paper/*.json"))
        self.assertGreater(len(files), 20)
        for f in files:
            text = cp_fill(f.read_text())
            with self.subTest(file=str(f.relative_to(ROOT))):
                self.assertEqual(errors_of(json.loads(text)), [])

    def test_new_pine_messages_pass(self):
        for action in ("OPEN", "CLOSE"):
            body = json.loads('{"action": "%s", "instrument": "SPY", "direction": "LONG"}' % action)
            self.assertEqual(errors_of(body), [])


def cp_fill(text):
    import re
    values = {"ticker": "SPY", "close": "640.5", "strategy.order.action": "buy", "strategy.order.contracts": "1",
              "strategy.market_position": "long", "strategy.prev_market_position": "flat",
              "alert_symbol": "SPY", "bot_symbol": "SPY", "last_price": "640.5"}
    text = re.sub(r"\{\{([a-z_.]+)\}\}", lambda m: values.get(m.group(1), m.group(0)), text)
    return re.sub(r"%([a-z_]+)%", lambda m: values.get(m.group(1), m.group(0)), text)


if __name__ == "__main__":
    unittest.main()
