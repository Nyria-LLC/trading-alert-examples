# Webhook alerts to OKX for crypto spot

To send your own crypto alerts to OKX, create a Nyria strategy with Custom webhook as the alert source and Crypto as the asset type, connect your OKX account, and `POST` a JSON body to the strategy's webhook URL from any program that can make an HTTPS request. The body names a pair, a side and an action. Nyria places the order in your own OKX account.

OKX takes market orders only. Nyria attaches no stop loss or take profit, and exits come from your exit alerts.

## What you need

- A program that can make an HTTPS `POST`, or a TradingView alert with a webhook URL. TradingView needs a paid plan with two-factor sign-in on.
- A free Nyria account and your OKX account. Test on Nyria Paper first; live trading is from $15 a month.

## How do I set up crypto alerts to OKX?

1. Connect OKX. In Nyria, select Integrations, then OKX. At okx.com/account/my-api, create a key with a passphrase and turn on Read and Trade. Leave Withdraw off and link Nyria's IP address to the key. Paste the API key, the secret key and the passphrase into Nyria. A demo-trading key connects the OKX demo account. Step by step: [Connect OKX](https://docs.nyria.io/integrations/brokers/okx).
2. Create a strategy. Select Create strategy and pick Custom webhook as the alert source, or TradingView. Set the asset type to Crypto, pick the pairs, and set what an entry and an exit do.
3. Copy the webhook URL from the strategy's Integration tab. It has the form `https://trades.nyria.io/webhooks/<your-strategy-token>`. Keep it in an environment variable and out of the repository.
4. Send a body from the list below with an HTTPS `POST` as `application/json`. In TradingView, paste the body into the alert's Message box and the URL into Webhook URL.
5. Back in Nyria, select Check format on the strategy. The strategy turns Active once Nyria reads every side.
6. Deploy a bot. Select Deploy bot, pick the OKX account on the Account step and set a Budget per entry. Deploy on Nyria Paper first.

## What must the alert say?

Nyria needs a pair, a direction and an action. Name the pair in full, such as `SOLUSDT`, and pick the same pair in the strategy. A pair the strategy does not list is rejected. The keys `ticker`, `instrument` and `symbol` mean the same thing. `action` is `OPEN` or `CLOSE`. Send `direction` with both to state the side outright. OKX takes market orders only. Send `order_type` as `market` or leave it out, and set the strategy to market orders.

## Alert messages

Each message below is a file in this folder and is read back by Nyria's alert tester through [`scripts/check_examples.py`](../../../scripts/check_examples.py). The pair is a placeholder; use your own. Send a file with curl, or with the senders in the parent folder ([`send_alert.sh`](../send_alert.sh) and [`send_alert.mjs`](../send_alert.mjs)):

```sh
curl -X POST "$NYRIA_WEBHOOK_URL" -H "Content-Type: application/json" --data-binary @crypto-open-market.json
```

**SOLUSDT market entry.** Buys SOLUSDT with a market order, sized from the bot's budget per entry.

```json
{
  "ticker": "SOLUSDT",
  "action": "OPEN",
  "direction": "LONG",
  "order_type": "market"
}
```

File: [`crypto-open-market.json`](crypto-open-market.json)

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

## OKX notes

- Spot pairs quoted in USDT, USDC or EUR, as market orders. A limit alert is refused, so set the strategy to market orders.
- OKX expires a trading key that has no IP address after 14 days without use, so link Nyria's IP address.

## Links

- [TradingView alerts to OKX on nyria.io](https://nyria.io/automate/tradingview-to-okx)
- [OKX on Nyria](https://nyria.io/integrations/okx) and [the OKX docs](https://docs.nyria.io/integrations/brokers/okx)
- [Webhook on Nyria](https://nyria.io/signals/webhooks)
- [Webhook setup in the docs](https://docs.nyria.io/alerts/custom-webhook)
- [Webhook payload reference](https://docs.nyria.io/webhook-reference)
- [FAQ](../../../FAQ.md)

Nothing here is financial advice, and an automated order can lose money. Read the [risk disclosure](https://docs.nyria.io/risk-disclosure) and run every new alert on paper first.
