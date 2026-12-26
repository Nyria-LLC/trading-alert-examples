# Webhook alerts to My Funded Perps for crypto perps

To send your own crypto perps alerts to My Funded Perps, create a Nyria strategy with Custom webhook as the alert source and Perps as the asset type, connect your My Funded Perps account, and `POST` a JSON body to the strategy's webhook URL from any program that can make an HTTPS request. The body names a market, a side and an action. Nyria places the order in your own My Funded Perps account.

## What you need

- A program that can make an HTTPS `POST`.
- A free Nyria account and your My Funded Perps account. Test on Nyria Paper first; live trading is from $15 a month.

## How do I set up perps alerts to My Funded Perps?

1. Connect My Funded Perps. In Nyria, select Integrations, then My Funded Perps. At My Funded Perps open Settings, then API Keys, and create a Read And Trade key. Read Only keys can't place orders. Paste the key into Nyria, pick the account Nyria should trade if the key reaches several, and select Connect My Funded Perps. Step by step: [Connect My Funded Perps](https://docs.nyria.io/integrations/brokers/myfundedperps).
2. Create a strategy. Select Create strategy and pick Custom webhook as the alert source. Set the asset type to Perps, pick the markets, and set Leverage and what an entry and an exit do on the long and short side.
3. Copy the webhook URL from the strategy's Integration tab. It has the form `https://trades.nyria.io/webhooks/<your-strategy-token>`. Keep it in an environment variable and out of the repository.
4. Send a body from the list below with an HTTPS `POST` as `application/json`.
5. Back in Nyria, select Check format on the strategy. The strategy turns Active once Nyria reads every side.
6. Deploy a bot. Select Deploy bot, pick the My Funded Perps account on the Account step and set a Budget per entry. Deploy on Nyria Paper first.

## What must the alert say?

Nyria needs a market, a direction (long or short) and an action (open or close). Name the market by its ticker, such as `BTC`. The keys `ticker`, `instrument` and `symbol` mean the same thing. `action` is `OPEN` or `CLOSE`. Send `direction` with both to state the side outright. My Funded Perps takes market orders only, so `order_type` is `market` or left out.

## Alert messages

Each message below is a file in this folder. The fields are the ones in the [webhook payload reference](https://docs.nyria.io/webhook-reference): `ticker`, `action`, `direction`, `order_type` and `price`. Send a file with curl, or with the senders in the parent folder ([`send_alert.sh`](../send_alert.sh) and [`send_alert.mjs`](../send_alert.mjs)):

```sh
curl -X POST "$NYRIA_WEBHOOK_URL" -H "Content-Type: application/json" --data-binary @perps-btc-open-long.json
```

**BTC perp long entry at market.** Opens a BTC perpetual long, sized from the bot's budget per entry.

```json
{
  "ticker": "BTC",
  "action": "OPEN",
  "direction": "LONG",
  "order_type": "market"
}
```

File: [`perps-btc-open-long.json`](perps-btc-open-long.json)

**BTC perp long exit.** Closes the BTC perpetual long to flat.

```json
{
  "ticker": "BTC",
  "action": "CLOSE",
  "direction": "LONG"
}
```

File: [`perps-btc-close-long.json`](perps-btc-close-long.json)

**BTC perp short entry at market.** Opens a BTC perpetual short.

```json
{
  "ticker": "BTC",
  "action": "OPEN",
  "direction": "SHORT",
  "order_type": "market"
}
```

File: [`perps-btc-open-short.json`](perps-btc-open-short.json)

**BTC perp short exit.** Closes the BTC perpetual short to flat.

```json
{
  "ticker": "BTC",
  "action": "CLOSE",
  "direction": "SHORT"
}
```

File: [`perps-btc-close-short.json`](perps-btc-close-short.json)

## What can an alert not do?

An alert cannot:

- **Set the size.** The bot sets it from its budget per entry, as notional in dollars. A `quantity` or `notional` key on an entry never sets a bot's size.
- **Place a stop, trailing or bracket order.** Nyria adds no stop and does not top up margin. Exits come from your exit alerts.
- **Close part of a position.** An exit closes the position to flat.
- **Be read twice.** The same body again within 30 seconds, or within 5 minutes with nothing else in between, is dropped as a duplicate.

## My Funded Perps notes

- Perpetual positions can be liquidated. Nyria places only the orders your alerts ask for. It adds no stop and does not top up your margin. Leverage sets the margin held against a position, not its size: a $100 budget per entry with BTC at $64,000 opens 0.00156 BTC.
- My Funded Perps is a funded-trader evaluation account, and Nyria trades it through the My Funded Perps API.
- Market orders only, long and short, with leverage up to My Funded Perps' limit for each symbol. Limit, take profit and stop orders aren't placed, and the alert is refused with a message that says so. An exit closes the position to flat.

## Links

- [Which crypto perps can I automate with Nyria?](https://nyria.io/perps)
- [My Funded Perps on Nyria](https://nyria.io/integrations/myfundedperps) and [the My Funded Perps docs](https://docs.nyria.io/integrations/brokers/myfundedperps)
- [Webhook on Nyria](https://nyria.io/signals/webhooks)
- [Webhook setup in the docs](https://docs.nyria.io/alerts/custom-webhook)
- [Webhook payload reference](https://docs.nyria.io/webhook-reference)
- [Crypto perpetuals in the docs](https://docs.nyria.io/strategies/crypto-perpetuals)
- [FAQ](../../../FAQ.md)

Nothing here is financial advice, and an automated order can lose money. Read the [risk disclosure](https://docs.nyria.io/risk-disclosure) and run every new alert on paper first.
