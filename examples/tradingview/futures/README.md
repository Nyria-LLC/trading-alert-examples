# TradingView alerts to futures at Tradovate and tastytrade

To automate TradingView alerts to a futures broker, create a Nyria strategy with TradingView as the alert source and Futures as the asset type, connect Tradovate or tastytrade, and paste the strategy's webhook URL into the TradingView alert. Each alert names a contract root such as `ES` or `NQ` and says open or close, and a bot places a market order for the front-month contract in your own account.

## A working example

[`futures_alert_message.pine`](futures_alert_message.pine) is a Pine Script v6 strategy that sends one message per order fill. It compiles on TradingView's own compiler. Add it to an `ES1!`, `NQ1!`, `MES1!` or `MNQ1!` chart, then create one alert:

1. Condition: the strategy, "Order fills only".
2. Message: exactly `{{strategy.order.alert_message}}`.
3. Notifications: tick Webhook URL and paste `https://trades.nyria.io/webhooks/<your-strategy-token>` from the strategy's Integration tab.

The script uses `syminfo.root`, so on `ES1!` its messages name `ES`:

```json
{"action": "OPEN", "instrument": "ES", "direction": "LONG"}
```

```json
{"action": "CLOSE", "instrument": "ES", "direction": "LONG"}
```

It trades one direction at a time, set by its Direction input, so every fill is a plain open or a plain close.

Using an indicator instead? Create one alert per side and write the contract in. The entry:

```json
{
  "action": "OPEN",
  "instrument": "ES",
  "direction": "LONG",
  "order_type": "market"
}
```

File: [`es-open-long.json`](es-open-long.json)

The exit, a second alert:

```json
{
  "action": "CLOSE",
  "instrument": "ES",
  "direction": "LONG"
}
```

File: [`es-close-long.json`](es-close-long.json)

## Set it up

1. Connect the broker in Nyria under Integrations. Tradovate needs a live account holding over $1,000, the API Access add-on and a signed CME Information License Agreement; its demo accounts connect under Paper trading. The steps for each broker are in [the Tradovate folder](../../webhook/tradovate/README.md) and [the tastytrade folder](../../webhook/tastytrade/README.md).
2. Create a strategy with TradingView as the alert source and Futures as the asset type, and pick the contracts.
3. Create the TradingView alert as above. TradingView sends webhooks on paid plans only, with two-factor sign-in on.
4. Select Check format, then deploy a bot on Nyria Paper first. Set the size there: a contract count, or a budget per entry that buys whole contracts.

## Limits

- Futures go to Tradovate and tastytrade only, as market orders, long or short.
- The alert cannot set the number of contracts. The bot sets it, and tastytrade takes up to 10 contracts per entry.
- Stop, trailing, bracket and OCO orders are refused for futures, so exits come from your exit alerts.
- Nyria trades the front month and does not roll a position. An alert that names a dated month is refused.
- TradingView can deliver an alert up to a minute late, and an automated order can lose money. Test on paper first.

Which contracts Nyria trades: [nyria.io/futures](https://nyria.io/futures).
