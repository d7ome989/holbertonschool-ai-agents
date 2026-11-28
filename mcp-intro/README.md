# MCP Servers in Python

## Description

A Programming Learning MCP Server built with FastMCP. It exposes a small local
dataset of programming topics, and a simple agent-like client uses it to answer
student questions.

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

## Requirements

* Python 3.10 or newer
* The packages in `requirements.txt` (FastMCP)
* No API keys or secrets

## Setup

Run all commands from the `mcp-intro` directory.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## How to Run the Server

```bash
python server/learning_server.py
```

The server uses the `stdio` transport and waits for a client.
Press `Ctrl+C` to stop it. You do not need to start it before running the
client or the agent, because they start it as a subprocess.

## How to Test the Server

```bash
python client/mcp_client.py
```

The script lists the tools and resources, calls both tools with valid and
invalid inputs, and reads the catalog. Server log messages are also printed.

Sample output:

```text
Tools: ['search_topics', 'get_topic_details']
Resources: ['topics://catalog']

search_topics {'query': 'java'}
[]

get_topic_details {'topic_id': 'unknown-topic'}
{"error":"Topic not found: 'unknown-topic'"}
```

## How to Run the Agent

```bash
python client/agent.py "I want to study Python decorators"
```

Without a question, the agent uses a default one. The answer is printed and
saved in `output/sample_agent_response.md`.

The agent is deterministic and does not use a language model. It starts the
server over `stdio`, calls `search_topics` for each keyword, picks the topic
with the most matches, and calls `get_topic_details`. It does not import the
server functions.

## Available Tools

| Tool | Input | Output |
|------|-------|--------|
| `search_topics` | `query` (string) | `id`, `title` and `summary` of topics whose title or key concepts contain the query, or an empty list |
| `get_topic_details` | `topic_id` (string) | The full topic, or an `error` message if the id is unknown |

## Available Resources

| URI | Content |
|-----|---------|
| `topics://catalog` | JSON string with the `id` and `title` of every topic |

## Third-Party MCP Server Review

**Server:** `mcp-server-time` (version 2026.11.27, MIT license), from the
`modelcontextprotocol/servers` repository:
<https://github.com/modelcontextprotocol/servers/tree/main/src/time>

* **What it does:** Gives the current time and converts between time zones.
* **Local or remote:** Local. It runs on my machine over `stdio`.
* **Tools:** `get_current_time`, `convert_time`, `get_time_ago`. They are all
  marked as read-only.
* **Resources:** None.
* **Permissions and credentials:** No API key or account. It runs as a local
  process with the permissions of the user who starts it.
* **One risk:** A third-party package runs code on my machine, so a malicious
  or compromised release could access my files.
* **One safety measure:** Install it in a separate virtual environment, pin the
  reviewed version, and check the source before upgrading.

**How it was inspected:**

```bash
python3 -m venv /tmp/timeenv
/tmp/timeenv/bin/pip install fastmcp mcp-server-time==2026.11.27
/tmp/timeenv/bin/python -c "
import asyncio
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

async def main():
    server = StdioTransport('/tmp/timeenv/bin/python', ['-m', 'mcp_server_time'])
    async with Client(server) as client:
        for tool in await client.list_tools():
            print(tool.name, '-', tool.description)

asyncio.run(main())
"
```

## Example Output

```markdown
# Study Assistant Response

**Question:** I want to study Python decorators. What should I review first?

## Recommended Topic: Python Decorators

**Why it is relevant:** It is the best match for the words in your question.
A decorator adds behavior to a function without changing its code.

## Review First (Prerequisites)

- Functions
- Scope

## Key Concepts

- Higher-order functions
- Wrapper functions

## Common Mistakes to Avoid

- Forgetting to return the wrapper function

## Practice Idea

Create a decorator that logs function calls.

## Other Related Topics

- python-async
```

## Known Limitations

* The search matches text only. It does not understand meaning or synonyms.
* The agent can choose a wrong topic. For example, a question about "Java
  decorators" still matches Python Decorators.
* The agent only reads English keywords.
* The dataset has only five topics.
* The JSON file is read again on every call.

## Reflection

1. **What problem does MCP solve?** Without it, every AI app needs a custom
   integration for every tool. MCP gives them one standard way to connect.
2. **What is the difference between a tool and a resource?** A tool is an action
   that runs with inputs. A resource is read-only data identified by a URI.
3. **What does the server expose?** Two tools (`search_topics` and
   `get_topic_details`) and one resource (`topics://catalog`).
4. **How does the agent use the server?** It connects through an MCP client,
   searches for topics, gets the details of the best one, and formats the answer.
5. **What should you check before using a third-party server?** Who made it,
   what it exposes, what permissions and credentials it needs, where it runs,
   and which version you install.
6. **What limitation did you observe?** The search is simple text matching, so
   the agent depends on the exact words in the question.

**Errors I met:** I first called `mcp.FastMcp()` instead of `mcp.run()`, and my
first JSON file had a comma after the last item.
