#!/usr/bin/env python3
"""Programming Learning MCP Server"""
import json
from pathlib import Path

from fastmcp import FastMCP

mcp = FastMCP("Programming Learning Server")

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "topics.json"


def load_topics() -> list[dict]:
    """Load all topics from the local JSON file."""
    with open(DATA_FILE, encoding="utf-8") as file:
        return json.load(file)


@mcp.tool
def search_topics(query: str) -> list[dict]:
    """Search programming topics by title or key concept.

    Returns the id, title and summary of each matching topic,
    or an empty list if nothing matches.
    """
    query = query.strip().lower()
    if not query:
        return []

    results = []
    for topic in load_topics():
        searchable = [topic["title"]] + topic["key_concepts"]
        if any(query in text.lower() for text in searchable):
            results.append({
                "id": topic["id"],
                "title": topic["title"],
                "summary": topic["summary"],
            })
    return results


if __name__ == "__main__":
    mcp.run()
