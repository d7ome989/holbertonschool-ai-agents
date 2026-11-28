#!/usr/bin/env python3
"""A simple agent-like client that answers study questions using MCP."""
import asyncio
import re
import sys
from pathlib import Path

from mcp_client import create_client

OUTPUT_FILE = (
    Path(__file__).resolve().parent.parent
    / "output" / "sample_agent_response.md"
)
DEFAULT_QUESTION = (
    "I want to study Python decorators. What should I review first?"
)
# Common words that do not describe a topic
STOP_WORDS = {
    "about", "and", "are", "can", "explain", "first", "for", "help",
    "how", "learn", "need", "please", "review", "should", "study",
    "teach", "the", "understand", "use", "want", "what", "with", "work",
    "you",
}


def extract_keywords(question: str) -> list[str]:
    """Return the useful words of the question without duplicates."""
    words = re.findall(r"[a-z]+", question.lower())
    keywords = [
        word for word in words
        if len(word) > 2 and word not in STOP_WORDS
    ]
    return list(dict.fromkeys(keywords))


async def find_topic(client, keywords: list[str]):
    """Return the id of the topic that matches the most keywords."""
    scores = {}
    for keyword in keywords:
        result = await client.call_tool("search_topics", {"query": keyword})
        for match in result.data or []:
            scores[match["id"]] = scores.get(match["id"], 0) + 1
    if not scores:
        return None, []
    best = max(scores, key=scores.get)
    return best, [key for key in scores if key != best]


def bullet_list(items: list[str]) -> str:
    """Format a list as Markdown bullets."""
    return "\n".join(f"- {item}" for item in items)


def format_answer(question: str, topic: dict, others: list[str]) -> str:
    """Build the student answer from the data returned by the server."""
    answer = f"""# Study Assistant Response

**Question:** {question}

## Recommended Topic: {topic["title"]}

**Why it is relevant:** It is the best match for the words in your question.
{topic["summary"]}

## Review First (Prerequisites)

{bullet_list(topic["prerequisites"])}

## Key Concepts

{bullet_list(topic["key_concepts"])}

## Common Mistakes to Avoid

{bullet_list(topic["common_mistakes"])}

## Practice Idea

{topic["practice_idea"]}
"""
    if others:
        answer += f"\n## Other Related Topics\n\n{bullet_list(others)}\n"
    return answer


async def answer_question(question: str) -> str:
    """Call the MCP tools and return the final answer."""
    async with create_client() as client:
        topic_id, others = await find_topic(
            client, extract_keywords(question)
        )
        if topic_id is not None:
            result = await client.call_tool(
                "get_topic_details", {"topic_id": topic_id}
            )
            if "error" not in result.data:
                return format_answer(question, result.data, others)

    return f"""# Study Assistant Response

**Question:** {question}

No matching topic was found in the local dataset.
"""


def main() -> None:
    """Read the question, print the answer and save it."""
    question = " ".join(sys.argv[1:]).strip() or DEFAULT_QUESTION
    answer = asyncio.run(answer_question(question))
    print(answer)
    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    OUTPUT_FILE.write_text(answer, encoding="utf-8")


if __name__ == "__main__":
    main()
