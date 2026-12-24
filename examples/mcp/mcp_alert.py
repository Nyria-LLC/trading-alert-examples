#!/usr/bin/env python3
"""Talk to Nyria's hosted MCP server with nothing but the standard library.

    export NYRIA_MCP_TOKEN='<your strategy token>'        # from the strategy's Integration tab
    python3 mcp_alert.py tools                              # list the tools, no token needed
    python3 mcp_alert.py info                               # which strategy this token sends to
    python3 mcp_alert.py bots                               # bots on it, live or paper
    python3 mcp_alert.py preview "OPEN SPY LONG"            # how Nyria reads the alert; places nothing
    python3 mcp_alert.py send "OPEN SPY LONG"               # places an order on every bot of the strategy

An MCP client such as Claude or Cursor does the same calls for you; this script shows what
goes over the wire. Preview first, and send only to a strategy whose bots are on Nyria Paper.
The token is read from the environment and never printed.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

ENDPOINT = "https://api.nyria.io/mcp"
TOOLS = {"info": "nyria_strategy_info", "bots": "nyria_list_bots", "preview": "nyria_preview_alert", "send": "nyria_send_alert"}


def rpc(method: str, params: dict | None = None, token: str | None = None) -> dict:
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}).encode()
    req = urllib.request.Request(ENDPOINT, body, headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} from the MCP server")
    # A server may answer as plain JSON or as one server-sent event.
    data_lines = [line[5:].strip() for line in raw.splitlines() if line.startswith("data:")]
    return json.loads(data_lines[-1] if data_lines else raw)


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in {"tools", *TOOLS}:
        sys.exit(__doc__)
    verb = sys.argv[1]

    if verb == "tools":
        for tool in rpc("tools/list")["result"]["tools"]:
            print(f"{tool['name']}: {tool['description'].split('.')[0]}.")
        return

    token = os.environ.get("NYRIA_MCP_TOKEN")
    if not token:
        sys.exit("Set NYRIA_MCP_TOKEN to the strategy token from the Integration tab.")

    arguments = {}
    if verb in {"preview", "send"}:
        if len(sys.argv) < 3:
            sys.exit(f"Usage: mcp_alert.py {verb} \"<alert message>\"")
        arguments = {"message": sys.argv[2]}

    answer = rpc("tools/call", {"name": TOOLS[verb], "arguments": arguments}, token)
    if "error" in answer:
        sys.exit(f"MCP error: {answer['error'].get('message', 'unknown')}")
    result = answer["result"]
    for part in result.get("content", []):
        if part.get("type") == "text":
            print(part["text"])
    if result.get("isError"):
        sys.exit(1)


if __name__ == "__main__":
    main()
