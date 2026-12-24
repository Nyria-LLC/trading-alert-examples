# Automate options trades from TradingView alerts

To automate options trades from TradingView alerts, put the alert on the stock or ETF chart and have it say only the ticker, open or close, and long or short. A Nyria strategy with Options as its asset type turns that into an options order at Charles Schwab, tastytrade, Alpaca, Tradier or Nyria Paper, and its leg rules pick the call or put, the strike and the expiration.

## A working example

[`options_alert_message.pine`](options_alert_message.pine) is a Pine Script v6 strategy that sends one message per order fill. It compiles on TradingView's own compiler with no errors or warnings. Add it to a `SPY`, `QQQ` or `NVDA` chart, then create one alert:

1. Condition: the strategy, "Order fills only".
2. Message: exactly `{{strategy.order.alert_message}}`.
3. Notifications: tick Webhook URL and paste `https://trades.nyria.io/webhooks/<your-strategy-token>` from the strategy's Integration tab.

On `SPY` with Direction set to Long, its messages are:

```json
{"ticker": "SPY", "action": "OPEN", "direction": "LONG"}
```

```json
{"ticker": "SPY", "action": "CLOSE", "direction": "LONG"}
```

LONG opens the strategy's long-side legs, such as a call bought at 0.40 delta. SHORT opens its short-side legs, such as a put. Set "Spread net limit" above 0 and the entry also carries `"order_type": "limit"` and `"limit_price"`, so a spread opens as one limit order at that net price. On options only `limit_price` sets the limit; `price` is read as the chart's price.

Using an indicator instead? Create one alert per side and write the message in. Each file below is read back by Nyria's public alert tester through [`scripts/check_examples.py`](../../../scripts/check_examples.py).

**Call entry.** Opens the long-side legs.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "LONG"
}
```

File: [`open-long.json`](open-long.json)

**Call exit.** Closes the option position the bot opened.

```json
{
  "ticker": "SPY",
  "action": "CLOSE",
  "direction": "LONG"
}
```

File: [`close-long.json`](close-long.json)

**Put entry.** Opens the short-side legs.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "SHORT"
}
```

File: [`open-short.json`](open-short.json)

**Spread entry at a net price.** Opens every leg of the long side as one order, limited to the net price.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "LONG",
  "order_type": "limit",
  "limit_price": 1.50
}
```

File: [`open-long-net-limit.json`](open-long-net-limit.json)

Check one before it fires. It needs no account and places no order:

```sh
python3 scripts/check_payload.py examples/tradingview/options/open-long.json --tester --asset options
```

## Set it up

1. Connect Charles Schwab, tastytrade, Alpaca or Tradier in Nyria under Integrations, with options trading approved on the account. Nyria Paper needs no broker.
2. Create a strategy with TradingView as the alert source and Options as the asset type. For each side, set each leg's call or put, how the strike is picked (by delta, by strikes from at-the-money, by target price or as an offset from another leg) and the expiration range.
3. Create the TradingView alert as above. TradingView sends webhooks on paid plans only, with two-factor sign-in on.
4. Select Check format, then Check and save. Deploy a bot on Nyria Paper first and watch each order on the Logs tab. Then deploy a second bot on your broker account.

The full walk-through, with a vertical call spread, is the guide [Automate TradingView options alerts](https://nyria.io/guides/automate-options-trading-from-tradingview-alerts).

## Limits

- A TradingView alert cannot name a contract. The strike and expiration always come from the strategy's rules, and the webhook has no field for delta or days to expiry. Expirations run 0 to 31 trading days out.
- Up to 4 legs on one expiration, every leg the same quantity: single calls and puts, verticals, iron condors, iron butterflies, straddles and strangles. Calendars, diagonals and ratio spreads cannot be built.
- The alert cannot set the number of contracts. The bot sets it from its budget per entry.
- A spread has defined risk only when every leg fills. If a broker rejects a protective long leg, a short leg can be left open.
- SPX and other index options need a broker that lists them. Alpaca does not.
- TradingView options alerts go to Charles Schwab, tastytrade, Alpaca, Tradier and Nyria Paper only.

This is software, not advice. Options can lose their whole premium, and a short leg can lose more. Test on paper first.
