#!/usr/bin/env python3
"""MCP client for the Programming Learning Server.

Run this file directly to test the server.
"""
import asyncio
import sys
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

SERVER_FILE = (
    Path(__file__).resolve().parent.parent / "server" / "learning_server.py"
)


def create_client() -> Client:
    """Create a client that starts the server as a stdio subprocess."""
    transport = StdioTransport(
        command=sys.executable,
        args=[str(SERVER_FILE)],
    )
    return Client(transport)


async def main() -> None:
    """Test the tools, the resource and invalid inputs."""
    async with create_client() as client:
        tools = await client.list_tools()
        print("Tools:", [tool.name for tool in tools])

        resources = await client.list_resources()
        print("Resources:", [str(item.uri) for item in resources])

        tests = [
            ("search_topics", {"query": "decorators"}),
            ("search_topics", {"query": "java"}),
            ("get_topic_details", {"topic_id": "recursion"}),
            ("get_topic_details", {"topic_id": "unknown-topic"}),
        ]
        for name, arguments in tests:
            result = await client.call_tool(name, arguments)
            print(f"\n{name} {arguments}")
            print(result.content[0].text if result.content else "[]")

        print("\nget_topic_details without topic_id")
        result = await client.call_tool(
            "get_topic_details", {}, raise_on_error=False
        )
        print("is_error:", result.is_error)
        print(result.content[0].text)

        catalog = await client.read_resource("topics://catalog")
        print("\ntopics://catalog")
        print(catalog[0].text)


if __name__ == "__main__":
    asyncio.run(main())
