from __future__ import annotations

from typing import Any

import requests


class YouTubeTool:
    """Fetches the authenticated user's YouTube channel data via the Data API v3.

    Designed to be used as an LLM tool — framework-agnostic.
    Requires a YouTube Data API v3 key and the target channel ID.
    """

    BASE_URL = "https://www.googleapis.com/youtube/v3"

    def __init__(
        self,
        api_key: str,
        channel_id: str,
        session: requests.Session | None = None,
    ) -> None:
        self.api_key = api_key
        self.channel_id = channel_id
        self.session = session or requests.Session()

    # ------------------------------------------------------------------
    # Public methods
    # ------------------------------------------------------------------

    def list_videos(self, max_results: int = 10) -> dict[str, Any]:
        """List the most recent videos from the channel's uploads playlist.

        Args:
            max_results: Maximum number of videos to return (1–50).

        Returns:
            {"videos": [...], "total_returned": int, "channel_id": str}

        Raises:
            requests.HTTPError: On a non-2xx API response.
            ValueError: If the channel ID is not found.
        """
        playlist_id = self._get_uploads_playlist_id()
        response = self.session.get(
            f"{self.BASE_URL}/playlistItems",
            params={
                "part": "snippet",
                "playlistId": playlist_id,
                "maxResults": max_results,
                "key": self.api_key,
            },
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        videos = [self._normalize_video_item(item) for item in items]
        return {
            "videos": videos,
            "total_returned": len(videos),
            "channel_id": self.channel_id,
        }

    def get_video_details(self, video_id: str) -> dict[str, Any]:
        """Get detailed statistics and metadata for a specific video.

        Args:
            video_id: The YouTube video ID (e.g. 'dQw4w9WgXcQ').

        Returns:
            dict with video_id, title, description, published_at, view_count,
            like_count, comment_count, thumbnail_url, tags.
            Returns an empty dict if the video ID is not found.

        Raises:
            requests.HTTPError: On a non-2xx API response.
        """
        response = self.session.get(
            f"{self.BASE_URL}/videos",
            params={
                "part": "snippet,statistics",
                "id": video_id,
                "key": self.api_key,
            },
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        if not items:
            return {}
        item = items[0]
        snippet = item.get("snippet", {})
        stats = item.get("statistics", {})
        return {
            "video_id": item.get("id", ""),
            "title": snippet.get("title", ""),
            "description": snippet.get("description", ""),
            "published_at": snippet.get("publishedAt", ""),
            "view_count": int(stats.get("viewCount", 0)),
            "like_count": int(stats.get("likeCount", 0)),
            "comment_count": int(stats.get("commentCount", 0)),
            "thumbnail_url": self._best_thumbnail(snippet.get("thumbnails", {})),
            "tags": snippet.get("tags", []),
        }

    def get_video_comments(
        self, video_id: str, max_results: int = 20
    ) -> dict[str, Any]:
        """Fetch top-level comments for a video ordered by relevance.

        Args:
            video_id: The YouTube video ID.
            max_results: Maximum number of comments to return (1–100).

        Returns:
            {"video_id": str, "comments": [...], "total_returned": int}

        Raises:
            requests.HTTPError: On a non-2xx API response.
        """
        response = self.session.get(
            f"{self.BASE_URL}/commentThreads",
            params={
                "part": "snippet",
                "videoId": video_id,
                "maxResults": max_results,
                "order": "relevance",
                "key": self.api_key,
            },
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        comments = [self._normalize_comment(item) for item in items]
        return {
            "video_id": video_id,
            "comments": comments,
            "total_returned": len(comments),
        }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _get_uploads_playlist_id(self) -> str:
        response = self.session.get(
            f"{self.BASE_URL}/channels",
            params={
                "part": "contentDetails",
                "id": self.channel_id,
                "key": self.api_key,
            },
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        if not items:
            raise ValueError(f"Channel not found: {self.channel_id}")
        return items[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    def _normalize_video_item(self, raw: dict) -> dict[str, Any]:
        snippet = raw.get("snippet", {})
        resource = snippet.get("resourceId", {})
        return {
            "video_id": resource.get("videoId", ""),
            "title": snippet.get("title", ""),
            "description": snippet.get("description", ""),
            "published_at": snippet.get("publishedAt", ""),
            "thumbnail_url": self._best_thumbnail(snippet.get("thumbnails", {})),
        }

    def _normalize_comment(self, raw: dict) -> dict[str, Any]:
        top = raw.get("snippet", {}).get("topLevelComment", {})
        snippet = top.get("snippet", {})
        return {
            "id": raw.get("id", ""),
            "author": snippet.get("authorDisplayName", ""),
            "text": snippet.get("textDisplay", ""),
            "like_count": int(snippet.get("likeCount", 0)),
            "published_at": snippet.get("publishedAt", ""),
        }

    def _best_thumbnail(self, thumbnails: dict) -> str:
        for size in ("maxres", "high", "medium", "default"):
            url = thumbnails.get(size, {}).get("url")
            if url:
                return url
        return ""
