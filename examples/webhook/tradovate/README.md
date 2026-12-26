# Webhook alerts to Tradovate for futures

To send your own futures alerts to Tradovate, create a Nyria strategy with Custom webhook as the alert source and Futures as the asset type, connect your Tradovate account, and `POST` a JSON body to the strategy's webhook URL from any program that can make an HTTPS request. The body names a contract, a side and an action. Nyria places a market order for that contract in your own Tradovate account.

## What you need

- A program that can make an HTTPS `POST`.
- A free Nyria account and your Tradovate account with futures enabled. Test on Nyria Paper first; live trading is from $15 a month.

## How do I set up futures alerts to Tradovate?

1. Connect Tradovate. In Nyria, select Integrations, then Tradovate. Tradovate needs a live account holding over $1,000 and a signed CME Information License Agreement. In Tradovate, open Application Settings, then Add-Ons, and subscribe to API Access. Select Generate API Key, sign the agreement, set Orders to Full Access and the other listed permissions to Read only, then copy the key ID and the secret, which Tradovate shows once. Paste your Tradovate username and password, the key ID, the secret and the account name, then select Connect Tradovate. Demo accounts start with DEMO and connect under Paper trading. Step by step: [Connect Tradovate](https://docs.nyria.io/integrations/brokers/tradovate).
2. Create a strategy. Select Create strategy and pick Custom webhook as the alert source. Set the asset type to Futures, pick the contracts, and set what an entry and an exit do on each side. Market order is the order type.
3. Copy the webhook URL from the strategy's Integration tab. It has the form `https://trades.nyria.io/webhooks/<your-strategy-token>`. Keep it in an environment variable and out of the repository.
4. Send a body from the list below with an HTTPS `POST` as `application/json`.
5. Back in Nyria, select Check format on the strategy. The strategy turns Active once Nyria reads every side.
6. Deploy a bot. Select Deploy bot, pick the Tradovate account on the Account step, and set the size: a contract count, or a budget per entry. Deploy on Nyria Paper first.

## What must the alert say?

Nyria needs a contract, a direction (long or short) and an action (open or close). Name the contract by its root: `ES`, `NQ`, `MES` or `MNQ`. `/ES` and `ES1!` work too. The keys `ticker`, `instrument` and `symbol` mean the same thing. `action` is `OPEN` or `CLOSE`. Send `direction` with both to state the side outright. Nyria trades the front month. An alert that names a dated month is refused, and Nyria does not roll a position.

## Alert messages

Each message below is a file in this folder. The fields are the ones in the [webhook payload reference](https://docs.nyria.io/webhook-reference): `ticker`, `action`, `direction` and `order_type`. Send a file with curl, or with the senders in the parent folder ([`send_alert.sh`](../send_alert.sh) and [`send_alert.mjs`](../send_alert.mjs)):

```sh
curl -X POST "$NYRIA_WEBHOOK_URL" -H "Content-Type: application/json" --data-binary @futures-es-open-long.json
```

### E-mini S&P 500 (ES)

**E-mini S&P 500 long entry at market.** Buys to open an ES long at market. The bot sets the number of contracts.

```json
{
  "ticker": "ES",
  "action": "OPEN",
  "direction": "LONG",
  "order_type": "market"
}
```

File: [`futures-es-open-long.json`](futures-es-open-long.json)

**E-mini S&P 500 long exit.** Sells to close the ES long.

```json
{
  "ticker": "ES",
  "action": "CLOSE",
  "direction": "LONG"
}
```

File: [`futures-es-close-long.json`](futures-es-close-long.json)

### E-mini Nasdaq-100 (NQ)

**E-mini Nasdaq-100 short entry at market.** Sells to open an NQ short.

```json
{
  "ticker": "NQ",
  "action": "OPEN",
  "direction": "SHORT",
  "order_type": "market"
}
```

File: [`futures-nq-open-short.json`](futures-nq-open-short.json)

**E-mini Nasdaq-100 short exit.** Buys to cover the NQ short.

```json
{
  "ticker": "NQ",
  "action": "CLOSE",
  "direction": "SHORT"
}
```

File: [`futures-nq-close-short.json`](futures-nq-close-short.json)

### Micro E-mini S&P 500 (MES)

**Micro E-mini S&P 500 long entry at market.** Buys to open an MES long.

```json
{
  "ticker": "MES",
  "action": "OPEN",
  "direction": "LONG",
  "order_type": "market"
}
```

File: [`futures-mes-open-long.json`](futures-mes-open-long.json)

**Micro E-mini S&P 500 long exit.** Sells to close the MES long.

```json
{
  "ticker": "MES",
  "action": "CLOSE",
  "direction": "LONG"
}
```

File: [`futures-mes-close-long.json`](futures-mes-close-long.json)

### Micro E-mini Nasdaq-100 (MNQ)

**Micro E-mini Nasdaq-100 short entry at market.** Sells to open an MNQ short.

```json
{
  "ticker": "MNQ",
  "action": "OPEN",
  "direction": "SHORT",
  "order_type": "market"
}
```

File: [`futures-mnq-open-short.json`](futures-mnq-open-short.json)

**Micro E-mini Nasdaq-100 short exit.** Buys to cover the MNQ short.

```json
{
  "ticker": "MNQ",
  "action": "CLOSE",
  "direction": "SHORT"
}
```

File: [`futures-mnq-close-short.json`](futures-mnq-close-short.json)

## What can an alert not do?

An alert cannot:

- **Set the number of contracts.** The bot sets it, as a contract count or as a budget per entry that buys whole contracts. A `quantity` or `notional` key on an entry never sets a bot's size.
- **Place a stop, trailing, bracket or OCO order.** These are refused for futures, and the alert fails with a message that says so. Exits come from your exit alerts.
- **Trade options on futures.** Nyria does not place them.
- **Be read twice.** The same body again within 30 seconds, or within 5 minutes with nothing else in between, is dropped as a duplicate.

## Tradovate notes

- You connect your own Tradovate API key. Tradovate decides which accounts can use API Access.
- Market orders only, long and short. Limit, stop, bracket and OCO orders aren't placed, and the alert is refused with a message that says so.
- Nyria trades the front month and does not roll a position.
- An exit closes the position to flat.

## Links

- [Which futures can I automate with Nyria?](https://nyria.io/futures): every contract with its own page
- [Tradovate on Nyria](https://nyria.io/integrations/tradovate) and [the Tradovate docs](https://docs.nyria.io/integrations/brokers/tradovate)
- [Webhook on Nyria](https://nyria.io/signals/webhooks)
- [Webhook setup in the docs](https://docs.nyria.io/alerts/custom-webhook)
- [Webhook payload reference](https://docs.nyria.io/webhook-reference)
- [Futures in the docs](https://docs.nyria.io/equity-types#futures)
- [FAQ](../../../FAQ.md)

Nothing here is financial advice, and an automated order can lose money. Read the [risk disclosure](https://docs.nyria.io/risk-disclosure) and run every new alert on paper first.
