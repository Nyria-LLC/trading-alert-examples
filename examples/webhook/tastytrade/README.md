# Webhook alerts to tastytrade

To send your own alerts to tastytrade, create a Nyria strategy with Custom webhook as the alert source, connect your tastytrade account, and `POST` a JSON or plain-text body to the strategy's webhook URL from any program that can make an HTTPS request. The body names a ticker, a side and an action. Nyria places the order in your tastytrade account.

## What you need

- A program that can make an HTTPS `POST`.
- A free Nyria account and your tastytrade account. Test on paper first; live trading is from $15 a month.

## How do I set up Webhook alerts to tastytrade?

1. Connect tastytrade. In Nyria, select Integrations, then the tastytrade card. Under Live trading select Connect live account. Sign in at tastytrade and select Authorize. Nyria imports every account under the login, and you pick the one a bot trades.
2. Create a strategy. Select Create strategy and pick Custom webhook as the alert source. Choose stocks or options as the asset type, and set what an entry and an exit do on each side.
3. Copy the webhook URL from the strategy's Integration tab. It has the form `https://trades.nyria.io/webhooks/<your-strategy-token>`. Keep it in an environment variable and out of the repository.
4. Send a body from the list below with an HTTPS `POST`. JSON goes as `application/json` and a line of text as `text/plain`.
5. Back in Nyria, select Check format on the strategy, then Check and save. The strategy turns Active once Nyria reads every side, and the Logs tab shows the ticker, side and contract it read.
6. Deploy a bot. Select Deploy bot, pick the tastytrade account on the Account step and set a Budget per entry. A bot on a live account needs a Nyria Pro plan, from $15 a month, or a Premium strategy you have bought. tastytrade connects live accounts only. Run the strategy on Nyria Paper first, then deploy a second bot on the tastytrade account.

## What must the alert say?

Nyria needs three things from an alert: a ticker, a direction (long or short) and an action (open or close). There is no fixed template. The keys `ticker`, `instrument` and `symbol` mean the same thing. `action` is `OPEN` or `CLOSE`, and `buy` and `sell` also work. Send `direction` with `OPEN` and `CLOSE` to state the side outright.

## Alert messages

Each message below is a file in this folder and is read back by Nyria's alert tester through [`scripts/check_examples.py`](../../../scripts/check_examples.py). The ticker and sample values are placeholders; use your own.

Send a file with curl, or with the senders in the parent folder ([`send_alert.sh`](../send_alert.sh) and [`send_alert.mjs`](../send_alert.mjs)):

```sh
curl -X POST "$NYRIA_WEBHOOK_URL" -H "Content-Type: application/json" --data-binary @stock-open-long.json
```

### Stocks and ETFs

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

**Short entry.** Sells to open an AAPL short. Short stock needs a margin account.

```json
{
  "ticker": "AAPL",
  "action": "OPEN",
  "direction": "SHORT"
}
```

File: [`stock-open-short.json`](stock-open-short.json)

**Short exit.** Buys to cover the AAPL short.

```json
{
  "ticker": "AAPL",
  "action": "CLOSE",
  "direction": "SHORT"
}
```

File: [`stock-close-short.json`](stock-close-short.json)

**Limit entry.** Buys to open SPY with a limit price.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "LONG",
  "order_type": "limit",
  "price": 760.25
}
```

File: [`stock-open-limit.json`](stock-open-limit.json)

**Second entry that is not a duplicate.** The same body sent twice is dropped as a duplicate. A different metadata.message_id makes each body unique, so a scale-in trades.

```json
{
  "ticker": "AAPL",
  "action": "OPEN",
  "direction": "LONG",
  "metadata": {
    "message_id": "scale-in-2026-11-02T13:31:15Z"
  }
}
```

File: [`scale-in-message-id.json`](scale-in-message-id.json)

**Plain text body.** Send it with Content-Type: text/plain. Opens a long AAPL position.

```text
AAPL long entry
```

File: [`plain-text.txt`](plain-text.txt)

### Options

**Option entry, contract from the strategy's rules.** For a strategy set to From my rules. The alert says only the direction; the leg rules pick the strike and expiration.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "LONG"
}
```

File: [`option-by-rules.json`](option-by-rules.json)

**Single call, contract in the alert.** For a strategy set to Provided in alert. Buys to open the SPY 780 call that expires 2027-03-19.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "LONG",
  "legs": [
    {
      "side": "CALL",
      "strike": 780,
      "expiration": "2027-03-19",
      "action": "buy_to_open"
    }
  ]
}
```

File: [`option-call-by-legs.json`](option-call-by-legs.json)

**Close that call.** Sells to close the SPY 780 call.

```json
{
  "ticker": "SPY",
  "action": "CLOSE",
  "direction": "LONG",
  "legs": [
    {
      "side": "CALL",
      "strike": 780,
      "expiration": "2027-03-19",
      "action": "sell_to_close"
    }
  ]
}
```

File: [`option-call-close.json`](option-call-close.json)

**Call vertical, two legs.** A bull call spread: buy the 780 call, sell the 785 call. One order for both legs.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "LONG",
  "legs": [
    {
      "side": "CALL",
      "strike": 780,
      "expiration": "2027-03-19",
      "action": "buy_to_open"
    },
    {
      "side": "CALL",
      "strike": 785,
      "expiration": "2027-03-19",
      "action": "sell_to_open"
    }
  ]
}
```

File: [`option-call-spread.json`](option-call-spread.json)

**Call credit spread with a net price.** A bear call spread for a net credit: sell the 800 call, buy the 805 call.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "SHORT",
  "price": 1.00,
  "legs": [
    {
      "side": "CALL",
      "strike": 800,
      "expiration": "2027-03-19",
      "action": "sell_to_open"
    },
    {
      "side": "CALL",
      "strike": 805,
      "expiration": "2027-03-19",
      "action": "buy_to_open"
    }
  ]
}
```

File: [`option-credit-spread.json`](option-credit-spread.json)

**Iron condor, four legs.** The most legs an order can carry, all on one expiration.

```json
{
  "ticker": "SPY",
  "action": "OPEN",
  "direction": "SHORT",
  "price": 2.00,
  "legs": [
    {
      "side": "PUT",
      "strike": 745,
      "expiration": "2027-03-19",
      "action": "sell_to_open"
    },
    {
      "side": "PUT",
      "strike": 740,
      "expiration": "2027-03-19",
      "action": "buy_to_open"
    },
    {
      "side": "CALL",
      "strike": 800,
      "expiration": "2027-03-19",
      "action": "sell_to_open"
    },
    {
      "side": "CALL",
      "strike": 805,
      "expiration": "2027-03-19",
      "action": "buy_to_open"
    }
  ]
}
```

File: [`option-iron-condor.json`](option-iron-condor.json)

### Futures

Futures take market orders only. Name the contract by its root. Nyria trades tastytrade's active front month, up to 10 contracts per entry, and the bot sets the number: a contract count, or a budget per entry that buys whole contracts. Your tastytrade account needs futures approval, and you accept the Futures Risk Disclosure before a bot trades futures live. Set the strategy's asset type to Futures.

#### E-mini S&P 500 (ES)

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

#### E-mini Nasdaq-100 (NQ)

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

#### Micro E-mini S&P 500 (MES)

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

#### Micro E-mini Nasdaq-100 (MNQ)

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

## How do options alerts work at tastytrade?

tastytrade takes options as single legs or spreads of up to 4 legs, sent as one order, all on one expiration. With contract selection set to Provided in alert, send a `legs` array with one entry per leg: `side` (`CALL` or `PUT`), `strike`, `expiration` as `YYYY-MM-DD`, and `action` (`buy_to_open`, `sell_to_open`, `buy_to_close` or `sell_to_close`). With From my rules, send no `legs` and the strategy's leg rules pick the contract. Calendars, diagonals and ratio spreads cannot be built, because every leg shares one expiration and one quantity. Change the strikes and the expiration in these files to a contract that exists on the day you use them.

## Can I trade futures at tastytrade?

Yes. tastytrade trades CME futures through Nyria, long and short, as market orders sent as Day. Stop, trailing, bracket and OCO orders are refused for futures, and Nyria does not roll a position. An alert cannot set the contract count: the bot does, and a `quantity` key never sets a bot's size. See [Futures in the docs](https://docs.nyria.io/equity-types#futures) and [which futures Nyria trades](https://nyria.io/futures).

## Can I trade crypto at tastytrade?

No. Crypto trading has been disabled through tastytrade's API since 29 June 2026. A crypto alert fails the entry with a crypto unavailable notice. Use Alpaca or Nyria Paper for crypto. See the [Alpaca folder](../alpaca/README.md) and the [Nyria Paper folder](../nyria-paper/README.md) for crypto spot.

## What can an alert not do?

An alert cannot:

- **Set the size.** Each bot sizes every order from its own budget per entry. A `quantity` or `notional` key on an entry never sets a bot's size.
- **Attach a stop or target.** Nyria places market and limit orders only. It sends no stop, bracket, OCO or trailing order to the broker. Exits come from your exit alerts.
- **Close part of a position, unless the strategy allows trims.** Turn on Allow trims, give the entry a quantity, then close with a percent or quantity. Spreads close in full.
- **Be read twice.** The same body again within 30 seconds, or within 5 minutes with nothing else in between, is dropped as a duplicate. Add a unique `metadata.message_id` to scale in.
- **Trade crypto at tastytrade.** tastytrade does not carry crypto through Nyria. Use Alpaca or Nyria Paper.

## tastytrade notes

- Live accounts only, connected through tastytrade's own sign-in. The password goes to tastytrade and never to Nyria.
- Market and limit orders. A spread goes as one order for all its legs, priced as a net debit or credit when it is a limit order.
- Day and Good till canceled go to tastytrade as set. tastytrade has no fill or kill, so a strategy set to Fill or kill sends Day.
- Futures are market orders only, whole contracts, up to 10 per entry, on tastytrade's active front month.
- Stocks in whole shares and options in whole contracts. Defined-risk spreads need options level 3 or higher at tastytrade.
- Crypto trading has been disabled through tastytrade's API since 29 June 2026. A crypto alert fails the entry with a crypto unavailable notice. Use Alpaca or Nyria Paper for crypto.
- MODIFY is refused at tastytrade. To re-price a resting entry, send CANCEL, then a new OPEN.

## Links

- [How to automate Webhook alerts to tastytrade](https://nyria.io/automate/webhook-to-tastytrade): the step-by-step page on nyria.io
- [Webhook on Nyria](https://nyria.io/signals/webhooks)
- [Guide: What is a trading webhook?](https://nyria.io/guides/what-is-a-trading-webhook)
- [tastytrade on Nyria](https://nyria.io/integrations/tastytrade) and [the tastytrade docs](https://docs.nyria.io/integrations/brokers/tastytrade)
- [Webhook setup in the docs](https://docs.nyria.io/alerts/custom-webhook)
- [Alert tester](https://nyria.io/tools/alert-tester): paste an alert and read the order Nyria would send. Nothing is traded and no account is needed.
- [Webhook payload reference](https://docs.nyria.io/webhook-reference)
- [FAQ](../../../FAQ.md)

Nothing here is financial advice, and an automated order can lose money. Read the [risk disclosure](https://docs.nyria.io/risk-disclosure) and run every new alert on paper first.
