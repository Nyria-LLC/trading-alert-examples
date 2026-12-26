#!/usr/bin/env python3
"""Check one alert payload against the Nyria webhook payload reference, offline.

    python3 scripts/check_payload.py examples/webhook/nyria-paper/stock-open-long.json
    echo '{"ticker": "SPY", "action": "OPEN", "direction": "LONG"}' | python3 scripts/check_payload.py -
    python3 scripts/check_payload.py alert.json --tester     # also ask the public alert tester

The rules come from https://docs.nyria.io/webhook-reference. The check needs no account and
sends nothing to a broker. With --tester the payload is also read by Nyria's public alert
tester, which places no order either.

Exit status is 0 when the payload has no errors. Warnings do not change it.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request

MAX_CHARS = 2000
ACTIONS = {"open", "close", "modify", "cancel", "flatten", "close_all", "buy", "sell", "entry", "exit"}
NEEDS_DIRECTION = {"open", "close"}
ORDER_TYPES = {"market", "limit"}
DIRECTIONS = {"long", "short"}
LEG_ACTIONS = {"buy_to_open", "sell_to_open", "buy_to_close", "sell_to_close"}
LEG_SIDES = {"call", "put"}
TICKER_KEYS = ("ticker", "instrument", "symbol")
KNOWN_KEYS = set(TICKER_KEYS) | {
    "action", "direction", "price", "order_type", "limit_price", "legs", "message", "close",
    "marketPosition", "prevMarketPosition", "contracts", "metadata", "timestamp", "bots", "alert",
    "stop_loss", "stop_loss_limit", "take_profit", "quantity", "notional",
}
PARTIAL_KEYS = ("percent", "close_percent", "percentage", "pct", "portion", "partial")
TESTER_URL = "https://api.nyria.io/public/alert-tester"


def is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_legs(legs, errors: list[str]) -> None:
    if not isinstance(legs, list) or not legs:
        errors.append("legs must be a list with one entry per leg")
        return
    if len(legs) > 4:
        errors.append(f"legs has {len(legs)} entries; an order carries at most 4")
    expirations = set()
    for i, leg in enumerate(legs, 1):
        if not isinstance(leg, dict):
            errors.append(f"leg {i} must be an object")
            continue
        if str(leg.get("side", "")).lower() not in LEG_SIDES:
            errors.append(f"leg {i}: side must be CALL or PUT")
        if str(leg.get("action", "")).lower() not in LEG_ACTIONS:
            errors.append(f"leg {i}: action must be one of {', '.join(sorted(LEG_ACTIONS))}")
        has_symbol = isinstance(leg.get("symbol"), str) and leg["symbol"]
        if not has_symbol:
            if not is_number(leg.get("strike")):
                errors.append(f"leg {i}: strike must be a number")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(leg.get("expiration", ""))):
                errors.append(f"leg {i}: expiration must be YYYY-MM-DD")
        expirations.add(leg.get("expiration") or leg.get("symbol"))
    if len(legs) > 1 and len({e for e in expirations if e}) > 1 and all(l.get("expiration") for l in legs if isinstance(l, dict)):
        errors.append("every leg of one order shares one expiration; calendars and diagonals cannot be built")


def check(body) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for a parsed alert body."""
    errors: list[str] = []
    warnings: list[str] = []
    if isinstance(body, dict) and isinstance(body.get("alert"), dict):
        body = body["alert"]
    if not isinstance(body, dict):
        return ["the body must be a JSON object, or plain text such as 'SPY long entry'"], warnings

    action = str(body.get("action", "")).strip().lower()
    if not action:
        errors.append("action is missing; send OPEN or CLOSE (or buy and sell)")
    elif action not in ACTIONS:
        errors.append(f"action '{body['action']}' is not one Nyria reads; use OPEN, CLOSE, MODIFY, CANCEL or FLATTEN")

    has_ticker = any(isinstance(body.get(k), str) and body[k].strip() for k in TICKER_KEYS)
    if not has_ticker and action not in {"flatten", "close_all"}:
        errors.append("a ticker is missing; send it as ticker, instrument or symbol")

    direction = str(body.get("direction", "")).strip().lower()
    if direction and direction not in DIRECTIONS:
        errors.append("direction must be LONG or SHORT")
    if action in NEEDS_DIRECTION and not direction and "marketPosition" not in body:
        warnings.append(f"{action.upper()} without direction: Nyria reads the side from the strategy, so state it outright")

    order_type = body.get("order_type")
    if order_type is not None and str(order_type).lower() not in ORDER_TYPES:
        errors.append("order_type must be market or limit; stop, stop-limit and trailing-stop orders are not available")
    if str(order_type).lower() == "limit":
        price = body.get("limit_price", body.get("price"))
        if not is_number(price) or price <= 0:
            errors.append("a limit order needs a price above 0 (limit_price on options)")
    for key in ("price", "limit_price"):
        if key in body and not is_number(body[key]):
            try:
                float(body[key])
                warnings.append(f"{key} is a quoted number; send it without quotes")
            except (TypeError, ValueError):
                errors.append(f"{key} must be a number")

    if "legs" in body:
        check_legs(body["legs"], errors)

    if "order_duration" in body:
        errors.append("order_duration is refused; duration is a strategy setting")
    for key in PARTIAL_KEYS:
        if key not in body or (is_number(body[key]) and body[key] >= 100):
            continue
        if key != "percent":
            errors.append(f"{key} is not a trim field; use percent or quantity")
        elif "legs" in body:
            errors.append("percent on a multi-leg close is refused; send the close without it")
        else:
            warnings.append("percent closes part only with Allow trims on; otherwise the whole position closes")
    if "bots" in body:
        bots = body["bots"]
        if not isinstance(bots, list) or not 1 <= len(bots) <= 20:
            errors.append("bots must be a list of 1 to 20 bot ids or account names")
    if "stop_loss_limit" in body and "stop_loss" not in body:
        errors.append("stop_loss_limit needs stop_loss in the same alert")

    for key in ("stop_loss", "stop_loss_limit", "take_profit"):
        if key in body:
            warnings.append(f"{key} is refused on live accounts and nothing is sent; send the stop or target as a CLOSE alert")
    for key in ("quantity", "notional"):
        if key in body:
            warnings.append(f"{key} never sets a bot's size; with Allow trims on it is only used to count trims")
    for key in sorted(set(body) - KNOWN_KEYS):
        warnings.append(f"'{key}' is not a documented field and Nyria ignores it")

    return errors, warnings


def ask_tester(text: str, source: str, asset: str) -> dict:
    data = json.dumps({"text": text, "source": source, "asset": asset}).encode()
    headers = {"Content-Type": "application/json", "x-csrf-token": "orpc", "User-Agent": "trading-alert-examples-check/1"}
    req = urllib.request.Request(TESTER_URL, data, headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read() or b"{}")
        except ValueError:
            return {"ok": False, "refusal": {"code": f"HTTP_{e.code}", "message": "the tester refused the request"}}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="alert file, or - for standard input")
    ap.add_argument("--tester", action="store_true", help="also read the alert with Nyria's public alert tester")
    ap.add_argument("--asset", default="stocks", choices=["stocks", "options", "crypto"], help="asset type for --tester")
    args = ap.parse_args(argv)

    text = (sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()).strip()
    if not text:
        print("error: the body is empty")
        return 1
    if len(text) > MAX_CHARS:
        print(f"error: the body is {len(text)} characters; the limit is {MAX_CHARS}")
        return 1

    try:
        body = json.loads(text)
    except ValueError:
        body = None
    if body is None and text[:1] in "{[":
        print("error: the body looks like JSON but does not parse")
        return 1

    if body is None:
        errors, warnings = [], ["plain text is read loosely; send JSON when the alert has to be exact"]
        source = "webhook"
    else:
        errors, warnings = check(body)
        source = "webhook"

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")

    if args.tester and not errors:
        answer = ask_tester(text, source, args.asset)
        print("tester:", json.dumps(answer, sort_keys=True)[:600])
        if answer.get("ok") is False:
            errors.append("the tester refused the alert")

    if not errors:
        print("ok: the payload matches the webhook payload reference")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
