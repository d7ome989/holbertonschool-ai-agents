# Programming Learning MCP Server

## MCP Architecture Summary

**MCP** is a standard way to connect AI apps to external data and tools.

**MCP Host:** It is the AI app that receives the user's question and answers it.

**MCP Client:** It sends the request to the server and brings back the result.
The host creates one client for each server.

**MCP Server:** It runs the tools and returns the data.

**Tools:** They are actions that the server can run, like searching topics.

**Resources:** They are read-only data, like the topic catalog.

**Least capabilities:** A server should expose only what it needs, because if
the agent makes a mistake, it can cause less damage.

**Example:** A student asks about Python decorators. The client sends a search
request, and the server searches `topics.json`.

## How to Run the Server

Run these commands from the `mcp-intro` directory. FastMCP requires
Python 3.10 or newer.

1. Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install the requirements:

```bash
pip install -r requirements.txt
```

3. Start the server:

```bash
python server/learning_server.py
```

The server uses the `stdio` transport and waits for a client.
Press `Ctrl+C` to stop it.
