"""Example: using InstagramTool with Claude (Anthropic SDK).

Install extra dep:
    pip install anthropic

Usage:
    INSTAGRAM_ACCESS_TOKEN=... ANTHROPIC_API_KEY=... python examples/with_claude.py
"""

import json
import os

import anthropic
from dotenv import load_dotenv

from instagram_tool import InstagramTool

load_dotenv()

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

tool = InstagramTool(access_token=os.environ["INSTAGRAM_ACCESS_TOKEN"])
client = anthropic.Anthropic()

# ---------------------------------------------------------------------------
# Agentic loop
# ---------------------------------------------------------------------------

def run(user_message: str) -> str:
    messages = [{"role": "user", "content": user_message}]
    tools = [tool.get_schema()]

    while True:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=4096,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            return next(b.text for b in response.content if b.type == "text")

        # Append assistant turn (must preserve tool_use blocks)
        messages.append({"role": "assistant", "content": response.content})

        # Execute each tool call and collect results
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            if block.name == "get_instagram_posts":
                result = tool.execute(**block.input)
            else:
                result = {"error": f"Unknown tool: {block.name}"}

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result),
            })

        messages.append({"role": "user", "content": tool_results})


# ---------------------------------------------------------------------------
# Example prompts
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    prompts = [
        "What did I post yesterday and how did it perform?",
        "Summarise my last week of posts. Which got the most engagement?",
        "What topics are my followers commenting about most?",
        "Give me 3 post ideas based on my recent content and what my audience liked.",
    ]

    for prompt in prompts:
        print(f"\n{'='*60}")
        print(f"USER: {prompt}")
        print(f"{'='*60}")
        print(run(prompt))
