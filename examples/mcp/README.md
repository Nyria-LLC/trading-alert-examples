# Paper trading from an AI agent (MCP)

An AI agent can send trade alerts to a Nyria strategy over MCP. A bot on that strategy turns each alert into an order. On a Nyria Paper bot the order is simulated, so no money moves.

## What you need

- A free Nyria account and a strategy with AI Agent (MCP) as the alert source.
- A bot on that strategy, deployed on Nyria Paper.
- The strategy's token, from the Integration tab. Keep it in an environment variable and out of every file.

## Connect an MCP client

Claude Code:

```sh
export NYRIA_MCP_TOKEN='<your strategy token>'
claude mcp add --transport http nyria https://api.nyria.io/mcp --header "Authorization: Bearer $NYRIA_MCP_TOKEN"
```

Cursor reads [`cursor-mcp.json`](cursor-mcp.json). Copy it to `.cursor/mcp.json` and start Cursor from a shell that has `NYRIA_MCP_TOKEN` set.

Then ask the agent: "Run nyria_list_bots, then preview an alert to buy SPY. Send nothing."

## Call the server without a client

[`mcp_alert.py`](mcp_alert.py) makes the same calls with the Python standard library, so you can see each request.

```sh
python3 mcp_alert.py tools                  # no token needed
python3 mcp_alert.py info
python3 mcp_alert.py bots
python3 mcp_alert.py preview "OPEN SPY LONG"
python3 mcp_alert.py send "OPEN SPY LONG"   # only on a strategy whose bots are all on Nyria Paper
```

The server offers eight tools. `nyria_preview_alert` reads an alert and places nothing. `nyria_send_alert` places orders on every bot of the strategy, so run `bots` first and check that each one says paper.

## What an agent alert can and cannot do

- It names a ticker, a side and whether it opens or closes: `OPEN SPY LONG`, `CLOSE SPY LONG`.
- It cannot set the size. Each bot sizes the order from its own budget per entry.
- A close closes the whole position. With Allow trims on, a percent or quantity closes part. Spreads close in full.
- A live account refuses `stop_loss` and `take_profit`. Send a stop or a target as its own `CLOSE` alert.

Check a JSON alert before the agent sends it with [`scripts/check_payload.py`](../../scripts/check_payload.py).
