# Webhook alerts to Webull

To send your own alerts to Webull, create a Nyria strategy with Custom webhook as the alert source, connect your Webull account, and `POST` a JSON or plain-text body to the strategy's webhook URL from any program that can make an HTTPS request. The body names a ticker, a side and an action. Nyria places the order in your own Webull account. Webull is in Beta on Nyria, for stocks and options.

## What you need

- A program that can make an HTTPS `POST`.
- A free Nyria account and your Webull account with approved API access. Test on Nyria Paper first; live trading is from $15 a month.

## How do I set up Webhook alerts to Webull?

1. Connect Webull. In the Webull Portal select Open API, then OpenAPI Application, and apply. Webull staff review each application, and Webull emails you when it is approved. Then select Generate Key under Open API, complete the SMS and MFA verification and copy the App Key and App Secret. In Nyria, select Integrations, then Webull, paste both values and select Connect Webull. Approve the request in the Webull app. Step by step: [Connect Webull](https://docs.nyria.io/integrations/brokers/webull).
2. Create a strategy. Select Create strategy and pick Custom webhook as the alert source. Choose stocks as the asset type, and set what an entry and an exit do on each side.
3. Copy the webhook URL from the strategy's Integration tab. It has the form `https://trades.nyria.io/webhooks/<your-strategy-token>`. Keep it in an environment variable and out of the repository.
4. Send a body from the list below with an HTTPS `POST` as `application/json`.
5. Back in Nyria, select Check format on the strategy, then Check and save. The Logs tab shows the ticker and side Nyria read.
6. Deploy a bot. Select Deploy bot, pick the Webull account on the Account step and set a Budget per entry. Deploy on Nyria Paper first.

## What must the alert say?

Nyria needs three things from an alert: a ticker, a direction (long or short) and an action (open or close). There is no fixed template. The keys `ticker`, `instrument` and `symbol` mean the same thing. `action` is `OPEN` or `CLOSE`, and `buy` and `sell` also work. Send `direction` with `OPEN` and `CLOSE` to state the side outright.

## Alert messages

Each message below is a file in this folder and is read back by Nyria's alert tester through [`scripts/check_examples.py`](../../../scripts/check_examples.py). The ticker is a placeholder; use your own.

**Smallest valid body.** A ticker and an action. Buys on a long-only strategy.

```json
{
  "ticker": "AAPL",
  "action": "buy"
}
```

File: [`buy-minimal.json`](buy-minimal.json)

**Long entry at market.** Buys to open AAPL at market.

```json
{
  "ticker": "AAPL",
  "action": "OPEN",
  "direction": "LONG",
  "order_type": "market"
}
```

File: [`stock-open-long.json`](stock-open-long.json)

**Long exit.** Closes the whole AAPL long. With Allow trims on, add `percent` or `quantity` to close part.

```json
{
  "ticker": "AAPL",
  "action": "CLOSE",
  "direction": "LONG"
}
```

File: [`stock-close-long.json`](stock-close-long.json)

## What can an alert not do?

An alert cannot:

- **Set the size.** Each bot sizes every order from its own budget per entry. A `quantity` or `notional` key on an entry never sets a bot's size.
- **Close part of a position, unless the strategy allows trims.** Turn on Allow trims, give the entry a quantity, then close with a percent or quantity. Spreads close in full.
- **Be read twice.** The same body again within 30 seconds, or within 5 minutes with nothing else in between, is dropped as a duplicate.

## Webull notes

- Webull is in Beta on Nyria. Webull staff approve each API application, which takes 1 to 2 business days at the fastest.
- Stocks and options. The same alert works at Charles Schwab, Tradier, tastytrade, Alpaca and Nyria Paper, because the bot you deploy decides where the order goes.

## Links

- [How to automate Webhook alerts to Webull](https://nyria.io/automate/webhook-to-webull): the step-by-step page on nyria.io
- [Webull on Nyria](https://nyria.io/integrations/webull) and [the Webull docs](https://docs.nyria.io/integrations/brokers/webull)
- [Webhook on Nyria](https://nyria.io/signals/webhooks)
- [Webhook setup in the docs](https://docs.nyria.io/alerts/custom-webhook)
- [Alert tester](https://nyria.io/tools/alert-tester): paste an alert and read the order Nyria would send. Nothing is traded and no account is needed.
- [Webhook payload reference](https://docs.nyria.io/webhook-reference)
- [FAQ](../../../FAQ.md)

Nothing here is financial advice, and an automated order can lose money. Read the [risk disclosure](https://docs.nyria.io/risk-disclosure) and run every new alert on paper first.
