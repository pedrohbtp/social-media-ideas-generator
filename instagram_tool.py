from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import requests


class InstagramTool:
    """Fetches the authenticated user's own Instagram posts via the Graph API.

    Designed to be used as an LLM tool — framework-agnostic.
    Call get_schema() to get the tool definition, execute() to run it.
    """

    BASE_URL = "https://graph.instagram.com/v21.0"
    FIELDS = "id,caption,like_count,comments_count,timestamp,media_type,permalink"
    COMMENT_FIELDS = "id,text,timestamp,username"

    def __init__(
        self,
        access_token: str,
        session: requests.Session | None = None,
    ) -> None:
        self.access_token = access_token
        self.session = session or requests.Session()

    # ------------------------------------------------------------------
    # Tool definition
    # ------------------------------------------------------------------

    def get_schema(self) -> dict[str, Any]:
        """Return a Claude / OpenAI compatible tool schema."""
        return {
            "name": "get_instagram_posts",
            "description": (
                "Fetch the authenticated user's recent Instagram posts including "
                "captions, engagement metrics (likes, comments), timestamps, and "
                "optionally the full comment text. Use this to understand what "
                "content the user has already posted, how it performed, and what "
                "their audience is saying."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "days_back": {
                        "type": "integer",
                        "description": (
                            "How many days back to fetch posts. "
                            "Defaults to 7 for the past week. Use 1 for yesterday only."
                        ),
                        "minimum": 1,
                        "maximum": 30,
                        "default": 7,
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of posts to return. Defaults to 10.",
                        "minimum": 1,
                        "maximum": 50,
                        "default": 10,
                    },
                    "include_comments": {
                        "type": "boolean",
                        "description": (
                            "Whether to fetch the text of each comment on every post. "
                            "Useful for understanding audience sentiment and questions. "
                            "Defaults to true."
                        ),
                        "default": True,
                    },
                },
                "required": [],
            },
        }

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def execute(
        self,
        days_back: int = 7,
        limit: int = 10,
        include_comments: bool = True,
    ) -> dict[str, Any]:
        """Fetch recent posts and return normalised data.

        Args:
            days_back: Only include posts from the last N days.
            limit: Maximum posts to request from the API.
            include_comments: If True, fetch and embed comment text for each post.

        Returns:
            {"posts": [...], "total_returned": int, "days_back": int}

        Raises:
            requests.HTTPError: On a non-2xx API response.
        """
        response = self.session.get(
            f"{self.BASE_URL}/me/media",
            params={
                "fields": self.FIELDS,
                "access_token": self.access_token,
                "limit": limit,
            },
        )
        response.raise_for_status()

        raw_posts: list[dict] = response.json().get("data", [])
        recent = self._filter_by_days(raw_posts, days_back)
        posts = [self._normalize_post(p) for p in recent]

        if include_comments:
            for post in posts:
                post["comments"] = self._fetch_comments(post["id"])

        return {
            "posts": posts,
            "total_returned": len(posts),
            "days_back": days_back,
        }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _fetch_comments(self, post_id: str) -> list[dict[str, Any]]:
        response = self.session.get(
            f"{self.BASE_URL}/{post_id}/comments",
            params={
                "fields": self.COMMENT_FIELDS,
                "access_token": self.access_token,
            },
        )
        response.raise_for_status()
        return [
            {
                "id": c.get("id", ""),
                "text": c.get("text", ""),
                "timestamp": c.get("timestamp", ""),
                "username": c.get("username", ""),
            }
            for c in response.json().get("data", [])
        ]

    def _filter_by_days(self, posts: list[dict], days_back: int) -> list[dict]:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days_back)
        result = []
        for post in posts:
            ts = post.get("timestamp", "")
            try:
                dt = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S+0000").replace(
                    tzinfo=timezone.utc
                )
            except ValueError:
                continue
            if dt >= cutoff:
                result.append(post)
        return result

    def _normalize_post(self, raw: dict) -> dict[str, Any]:
        return {
            "id": raw.get("id", ""),
            "caption": raw.get("caption") or "",
            "like_count": raw.get("like_count", 0),
            "comments_count": raw.get("comments_count", 0),
            "timestamp": raw.get("timestamp", ""),
            "media_type": raw.get("media_type", ""),
            "permalink": raw.get("permalink", ""),
        }
