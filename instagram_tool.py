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
                "captions, engagement metrics (likes, comments), and timestamps. "
                "Use this to understand what content the user has already posted "
                "and how it performed."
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
                },
                "required": [],
            },
        }

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def execute(self, days_back: int = 7, limit: int = 10) -> dict[str, Any]:
        """Fetch recent posts and return normalised data.

        Args:
            days_back: Only include posts from the last N days.
            limit: Maximum posts to request from the API.

        Returns:
            {"posts": [...], "total_returned": int, "days_back": int}

        Raises:
            requests.HTTPError: On a non-2xx API response.
        """
        url = f"{self.BASE_URL}/me/media"
        params = {
            "fields": self.FIELDS,
            "access_token": self.access_token,
            "limit": limit,
        }

        response = self.session.get(url, params=params)
        response.raise_for_status()

        raw_posts: list[dict] = response.json().get("data", [])
        recent = self._filter_by_days(raw_posts, days_back)
        posts = [self._normalize_post(p) for p in recent]

        return {
            "posts": posts,
            "total_returned": len(posts),
            "days_back": days_back,
        }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _filter_by_days(self, posts: list[dict], days_back: int) -> list[dict]:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days_back)
        result = []
        for post in posts:
            ts = post.get("timestamp", "")
            try:
                # API returns ISO 8601 e.g. "2026-03-27T08:30:00+0000"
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
