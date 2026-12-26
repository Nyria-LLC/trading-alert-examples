# Discord alerts to Charles Schwab

To automate Discord alerts to Charles Schwab, invite the Nyria bot to a Discord server you run, pick the alerts channel in a Nyria strategy, and connect your Charles Schwab account. Each call posted in that channel, such as `SPY long entry`, becomes an order. Nyria places the order in your Charles Schwab account. You need no webhook and no TradingView plan.

## What you need

- A Discord server you run, with the permission to add a bot.
- A free Nyria account and your Charles Schwab account. Test on paper first; live trading is from $15 a month.

## How do I set up Discord alerts to Schwab?

1. Connect Schwab. In Nyria, select Integrations, then the Charles Schwab card, then Connect live account. Sign in at schwab.com and select Allow on the Authorize App screen. No developer account or API key is needed. Schwab ends Nyria's access every 7 days. Select Reconnect live account and sign in again each week.
2. Create a strategy. Select Create strategy and pick Discord as the alert source. Choose stocks or options as the asset type, and set what an entry and an exit do on each side.
3. Link Discord. Under Integrations open the Discord card and select Connect Discord. Nyria asks Discord only for your identity and server list.
4. Invite the bot. On the strategy's Discord channel step select Invite bot to server. You need the Manage Server permission on a server you run. The bot asks for one permission, View Channels, and only reads.
5. Choose one channel. Threads, other channels and direct messages are not read. Add an author or keyword filter if others post there.
6. Assign a real message from the channel to each side the strategy uses, such as Long entry and Long exit, and check what Nyria parsed.
7. Deploy a bot. Select Deploy bot, pick the Schwab account on the Account step and set a Budget per entry. A bot on a live account needs a Nyria Pro plan, from $15 a month, or a Premium strategy you have bought. Schwab has no paper account to connect. Run the strategy on Nyria Paper first, then deploy a second bot on the Schwab account.

## What must the alert say?

Nyria needs three things from an alert: a ticker, a direction (long or short) and an action (open or close). There is no fixed template. Write the call the way a trader would: `SPY long entry`, `BTO SPY 3/19 780C`, `Close SPY long`. Case, trailing punctuation, emoji and `@everyone` are ignored. Nyria reads one channel, from any member, bot or webhook, and does not read edits.

## Alert messages

Each message below is a file in this folder and is read back by Nyria's alert tester through [`scripts/check_examples.py`](../../../scripts/check_examples.py). The ticker and sample values are placeholders; use your own.

### Stocks and ETFs

**Long entry.** Opens a long SPY position.

```text
SPY long entry
```

File: [`long-entry.txt`](long-entry.txt)

**Long entry, other word order.** Opens a long SPY position.

```text
long SPY here
```

File: [`long-here.txt`](long-here.txt)

**Entry with a price in the line.** Opens a long NVDA position. The number is a price in the text, not a size.

```text
NVDA long here 228
```

File: [`price-in-line.txt`](price-in-line.txt)

**Short entry.** Opens a short SPY position. Short stock needs a margin account.

```text
SPY short entry
```

File: [`short-entry.txt`](short-entry.txt)

**Exit.** Closes the SPY long.

```text
Close SPY long
```

File: [`close-long.txt`](close-long.txt)

**Exit, as a sentence.** Closes the NVDA long.

```text
Sold NVDA, closing the long
```

File: [`close-sentence.txt`](close-sentence.txt)

### Options

**Buy to open a call.** Buys to open the SPY 780 call that expires 12/18.

```text
BTO SPY 3/19 780C
```

File: [`option-bto.txt`](option-bto.txt)

**Sell to close a call.** Closes the SPY long option position.

```text
STC SPY 780c 3/19
```

File: [`option-stc.txt`](option-stc.txt)

**Buy to open with a price.** Buys to open the AAPL 345 call that expires 11/20. The order type comes from the strategy's setting.

```text
BTO AAPL 345c 2/19 @ 12.50
```

File: [`option-bto-premium.txt`](option-bto-premium.txt)

**Call spread in one line.** Buys the 780 call and sells the 785 call, both expiring 3/19, as one spread.

```text
SPY 3/19 780C/785C bull call spread
```

File: [`option-spread.txt`](option-spread.txt)

### What Nyria does not trade

**Commentary.** Refused: a message with no trade in it places no order, and the strategy logs the reason.

```text
watching TSLA into earnings, no position yet
```

File: [`not-an-alert.txt`](not-an-alert.txt)

## How do options alerts work at Schwab?

Schwab takes options as single legs or spreads of up to 4 legs, sent as one order. Write the contract the way the caller already does, as `BTO SPY 3/19 780C`, and set the strategy's contract selection to Provided in alert. Always include the expiration. On a Provided in alert strategy, an entry with no date uses the nearest listed expiration, which can be today's. Or set the strategy to From my rules and let its leg rules pick the contract.

## Can I trade crypto at Schwab?

No. Schwab's API does not offer crypto, so a crypto alert places no order at Schwab. Use Alpaca or Nyria Paper for crypto. See the [Alpaca folder](../alpaca/README.md) and the [Nyria Paper folder](../nyria-paper/README.md) for crypto spot.

## What can an alert not do?

An alert cannot:

- **Set the size.** Each bot sizes every order from its own budget per entry. A `quantity` or `notional` key on an entry never sets a bot's size.
- **Attach a stop or target.** Nyria places market and limit orders only. It sends no stop, bracket, OCO or trailing order to the broker. Exits come from your exit alerts.
- **Close part of a position, unless the strategy allows trims.** Turn on Allow trims, give the entry a quantity, then close with a percent or quantity. Spreads close in full.
- **Undo an order by editing the message.** Editing or deleting a message after Nyria has traded on it does not reverse, change or cancel the order.
- **Trade crypto at Schwab.** Schwab does not carry crypto through Nyria. Use Alpaca or Nyria Paper.

## Charles Schwab notes

- Live accounts only, connected through Schwab's own sign-in. Nyria's token places and cancels orders and cannot move money.
- Stocks in whole shares and options in whole contracts. Nyria enters whole shares, so Schwab Stock Slices are not used for entries.
- Market and limit orders. A spread goes as one order for all its legs, priced as a net debit or credit when it is a limit order.
- The strategy's Duration goes to Schwab as set: Day, Good till canceled or Fill or kill.
- Schwab needs options approval at the level the trade requires. Spreads need a higher level than buying calls or puts.
- Short stock and short spreads need a margin account.
- Schwab's API does not offer crypto, so a crypto alert places no order at Schwab. Use Alpaca or Nyria Paper for crypto.
- MODIFY is refused at Schwab. To re-price a resting entry, send CANCEL, then a new OPEN.

## Links

- [How to automate Discord alerts to Charles Schwab](https://nyria.io/automate/discord-to-schwab): the step-by-step page on nyria.io
- [Discord on Nyria](https://nyria.io/signals/discord)
- [Guide: Discord alerts to broker orders](https://nyria.io/guides/discord-alerts-to-broker)
- [Charles Schwab on Nyria](https://nyria.io/integrations/schwab) and [the Charles Schwab docs](https://docs.nyria.io/integrations/brokers/schwab)
- [Discord setup in the docs](https://docs.nyria.io/alerts/discord)
- [Alert tester](https://nyria.io/tools/alert-tester): paste an alert and read the order Nyria would send. Nothing is traded and no account is needed.
- [Webhook payload reference](https://docs.nyria.io/webhook-reference)
- [FAQ](../../../FAQ.md)

Nothing here is financial advice, and an automated order can lose money. Read the [risk disclosure](https://docs.nyria.io/risk-disclosure) and run every new alert on paper first.
