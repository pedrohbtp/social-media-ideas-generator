"""Example: using InstagramTool with OpenAI (function calling).

Install extra dep:
    pip install openai

Usage:
    INSTAGRAM_ACCESS_TOKEN=... OPENAI_API_KEY=... python examples/with_openai.py
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from instagram_tool import InstagramTool

load_dotenv()

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

tool = InstagramTool(access_token=os.environ["INSTAGRAM_ACCESS_TOKEN"])
client = OpenAI()

# InstagramTool.get_schema() returns a Claude-style schema.
# OpenAI wraps it in {"type": "function", "function": {...}} with "parameters"
# instead of "input_schema".
def _to_openai_tool(schema: dict) -> dict:
    return {
        "type": "function",
        "function": {
            "name": schema["name"],
            "description": schema["description"],
            "parameters": schema["input_schema"],
        },
    }


# ---------------------------------------------------------------------------
# Agentic loop
# ---------------------------------------------------------------------------

def run(user_message: str) -> str:
    messages = [{"role": "user", "content": user_message}]
    tools = [_to_openai_tool(tool.get_schema())]

    while True:
        response = client.chat.completions.create(
            model="gpt-4o",
            tools=tools,
            messages=messages,
        )

        choice = response.choices[0]
        messages.append(choice.message)  # append assistant turn

        if choice.finish_reason == "stop":
            return choice.message.content

        if choice.finish_reason != "tool_calls":
            break

        for tc in choice.message.tool_calls:
            if tc.function.name == "get_instagram_posts":
                kwargs = json.loads(tc.function.arguments)
                result = tool.execute(**kwargs)
            else:
                result = {"error": f"Unknown tool: {tc.function.name}"}

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result),
            })

    return ""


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
