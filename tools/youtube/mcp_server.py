from __future__ import annotations

import os

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from youtube_tool import YouTubeTool

load_dotenv()

mcp = FastMCP("youtube-tool")


def _tool() -> YouTubeTool:
    api_key = os.getenv("YOUTUBE_API_KEY")
    channel_id = os.getenv("YOUTUBE_CHANNEL_ID")
    if not api_key or not channel_id:
        raise ValueError(
            "YOUTUBE_API_KEY and YOUTUBE_CHANNEL_ID must be set in the environment"
        )
    return YouTubeTool(api_key, channel_id)


@mcp.tool()
def list_youtube_videos(max_results: int = 10) -> dict:
    """List the most recent videos from the configured YouTube channel, including
    title, description, published date, and thumbnail URL. Use this to get an
    overview of published content and discover video IDs for further queries.

    Args:
        max_results: Maximum number of videos to return (1–50). Defaults to 10.
    """
    return _tool().list_videos(max_results=max_results)


@mcp.tool()
def get_youtube_video_details(video_id: str) -> dict:
    """Get detailed information for a specific YouTube video including view count,
    like count, comment count, tags, and full description. Use video IDs returned
    by list_youtube_videos.

    Args:
        video_id: The YouTube video ID (e.g. 'dQw4w9WgXcQ').
    """
    return _tool().get_video_details(video_id=video_id)


@mcp.tool()
def get_youtube_video_comments(video_id: str, max_results: int = 20) -> dict:
    """Fetch top-level comments for a YouTube video ordered by relevance. Useful
    for understanding what the audience is saying and finding engagement patterns.

    Args:
        video_id: The YouTube video ID.
        max_results: Maximum number of comments to return (1–100). Defaults to 20.
    """
    return _tool().get_video_comments(video_id=video_id, max_results=max_results)


if __name__ == "__main__":
    mcp.run(transport="stdio")
