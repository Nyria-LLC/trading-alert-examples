# Webhook alerts to Kraken for crypto spot

To send your own crypto alerts to Kraken, create a Nyria strategy with Custom webhook as the alert source and Crypto as the asset type, connect your Kraken account, and `POST` a JSON body to the strategy's webhook URL from any program that can make an HTTPS request. The body names a pair, a side and an action. Nyria places the order in your own Kraken account.

Kraken takes market and limit orders. Nyria attaches no stop loss or take profit, and exits come from your exit alerts.

## What you need

- A program that can make an HTTPS `POST`, or a TradingView alert with a webhook URL. TradingView needs a paid plan with two-factor sign-in on.
- A free Nyria account and your Kraken account. Test on Nyria Paper first; live trading is from $15 a month.

## How do I set up crypto alerts to Kraken?

1. Connect Kraken. In Nyria, select Integrations, then Kraken. At Kraken, select Settings, then the API tab, and create a key with Query Funds, Query Open Orders & Trades, Query Closed Orders & Trades, Modify Orders and Cancel/Close Orders turned on. Leave Withdraw Funds and Deposit Funds off. Paste the API key and the private key into Nyria. Step by step: [Connect Kraken](https://docs.nyria.io/integrations/brokers/kraken).
2. Create a strategy. Select Create strategy and pick Custom webhook as the alert source, or TradingView. Set the asset type to Crypto, pick the pairs, and set what an entry and an exit do.
3. Copy the webhook URL from the strategy's Integration tab. It has the form `https://trades.nyria.io/webhooks/<your-strategy-token>`. Keep it in an environment variable and out of the repository.
4. Send a body from the list below with an HTTPS `POST` as `application/json`. In TradingView, paste the body into the alert's Message box and the URL into Webhook URL.
5. Back in Nyria, select Check format on the strategy. The strategy turns Active once Nyria reads every side.
6. Deploy a bot. Select Deploy bot, pick the Kraken account on the Account step and set a Budget per entry. Deploy on Nyria Paper first.

## What must the alert say?

Nyria needs a pair, a direction and an action. Name the pair in full, such as `SOLUSDT`, and pick the same pair in the strategy. A pair the strategy does not list is rejected. The keys `ticker`, `instrument` and `symbol` mean the same thing. `action` is `OPEN` or `CLOSE`. Send `direction` with both to state the side outright. `order_type` is `market` or `limit`. Send `price` with `limit`. Leave `order_type` out and the strategy's order type applies.

## Alert messages

Each message below is a file in this folder and is read back by Nyria's alert tester through [`scripts/check_examples.py`](../../../scripts/check_examples.py). The pair and the price are placeholders; use your own. Send a file with curl, or with the senders in the parent folder ([`send_alert.sh`](../send_alert.sh) and [`send_alert.mjs`](../send_alert.mjs)):

```sh
curl -X POST "$NYRIA_WEBHOOK_URL" -H "Content-Type: application/json" --data-binary @crypto-open-limit.json
```

**SOLUSDT limit entry.** Rests a limit buy at the price.

```json
{
  "ticker": "SOLUSDT",
  "action": "OPEN",
  "direction": "LONG",
  "order_type": "limit",
  "price": 70
}
```

File: [`crypto-open-limit.json`](crypto-open-limit.json)

**SOLUSDT entry, order type from the strategy.** Leaves `order_type` out, so the strategy's setting applies.

```json
{
  "ticker": "SOLUSDT",
  "action": "OPEN",
  "direction": "LONG"
}
```

File: [`crypto-open-long.json`](crypto-open-long.json)

**SOLUSDT exit.** Sells the SOLUSDT position.

```json
{
  "ticker": "SOLUSDT",
  "action": "CLOSE",
  "direction": "LONG"
}
```

File: [`crypto-close-long.json`](crypto-close-long.json)

## What can an alert not do?

An alert cannot:

- **Set the size.** Each bot sizes every order from its own budget per entry. A `quantity` or `notional` key on an entry never sets a bot's size.
- **Attach a stop loss or take profit.** Nyria sends no stop, bracket, OCO or trailing order to the broker. Exits come from your exit alerts.
- **Close part of a position, unless the strategy allows trims.** Turn on Allow trims, give the entry a quantity, then close with a percent or quantity. Spreads close in full.
- **Be read twice.** The same body again within 30 seconds, or within 5 minutes with nothing else in between, is dropped as a duplicate.

## Kraken notes

- Pairs Kraken lists, in fractional coin amounts, as market and limit orders.
- Kraken offers an IP address restriction on a key. It is optional.

## Links

- [TradingView alerts to Kraken on nyria.io](https://nyria.io/automate/tradingview-to-kraken)
- [Kraken on Nyria](https://nyria.io/integrations/kraken) and [the Kraken docs](https://docs.nyria.io/integrations/brokers/kraken)
- [Webhook on Nyria](https://nyria.io/signals/webhooks)
- [Webhook setup in the docs](https://docs.nyria.io/alerts/custom-webhook)
- [Webhook payload reference](https://docs.nyria.io/webhook-reference)
- [FAQ](../../../FAQ.md)

Nothing here is financial advice, and an automated order can lose money. Read the [risk disclosure](https://docs.nyria.io/risk-disclosure) and run every new alert on paper first.
