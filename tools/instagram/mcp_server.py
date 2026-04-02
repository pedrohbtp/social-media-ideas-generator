from __future__ import annotations

import os

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from instagram_tool import InstagramTool

load_dotenv()

mcp = FastMCP("social-media-ideas-generator")


def _tool() -> InstagramTool:
    token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
    if not token:
        raise ValueError("INSTAGRAM_ACCESS_TOKEN is not set in the environment")
    return InstagramTool(token)


@mcp.tool()
def get_instagram_posts(
    days_back: int = 7,
    limit: int = 10,
    include_comments: bool = True,
) -> dict:
    """Fetch the authenticated user's recent Instagram posts including captions,
    engagement metrics (likes, comments), timestamps, and optionally the full
    comment text. Use this to understand what content the user has already posted,
    how it performed, and what their audience is saying.

    Args:
        days_back: Only include posts from the last N days (1–30). Defaults to 7.
        limit: Maximum number of posts to return (1–50). Defaults to 10.
        include_comments: Whether to fetch the text of each comment. Defaults to True.
    """
    return _tool().execute(
        days_back=days_back,
        limit=limit,
        include_comments=include_comments,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
