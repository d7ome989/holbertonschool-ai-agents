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


@mcp.tool
def get_topic_details(topic_id: str) -> dict:
    """Return full information for a topic by its id.

    Returns a dictionary with an "error" key if the id does not exist.
    """
    topic_id = topic_id.strip().lower()
    for topic in load_topics():
        if topic["id"] == topic_id:
            return topic
    return {"error": f"Topic not found: '{topic_id}'"}


@mcp.resource("topics://catalog")
def get_topic_catalog() -> str:
    """Return the ids and titles of all available topics (read-only)."""
    catalog = [
        {"id": topic["id"], "title": topic["title"]}
        for topic in load_topics()
    ]
    return json.dumps(catalog)


if __name__ == "__main__":
    mcp.run(show_banner=False)
