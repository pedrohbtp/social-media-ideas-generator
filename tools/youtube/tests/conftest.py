from unittest.mock import MagicMock

import pytest
import requests


def _make_response(data: dict, status_code: int = 200) -> MagicMock:
    """Build a fake requests.Response."""
    r = MagicMock()
    r.status_code = status_code
    r.json.return_value = data
    if status_code >= 400:
        r.raise_for_status.side_effect = requests.HTTPError(response=r)
    else:
        r.raise_for_status.return_value = None
    return r


@pytest.fixture
def channel_response():
    """Mock response for GET /channels?part=contentDetails."""
    return {
        "items": [
            {
                "kind": "youtube#channel",
                "etag": "xxxx",
                "id": "UCtest123",
                "contentDetails": {
                    "relatedPlaylists": {
                        "uploads": "UUtest123",
                        "likes": "LLtest123",
                    }
                },
            }
        ]
    }


@pytest.fixture
def playlist_items_response():
    """Mock response for GET /playlistItems."""
    return {
        "items": [
            {
                "kind": "youtube#playlistItem",
                "etag": "xxxx",
                "id": "playlistItem1",
                "snippet": {
                    "publishedAt": "2026-03-25T10:00:00Z",
                    "title": "How to Make the Perfect Cup of Coffee",
                    "description": "In this video I walk you through my morning coffee ritual.",
                    "thumbnails": {
                        "default": {"url": "https://i.ytimg.com/vi/abc123/default.jpg"},
                        "high": {"url": "https://i.ytimg.com/vi/abc123/hqdefault.jpg"},
                    },
                    "resourceId": {
                        "kind": "youtube#video",
                        "videoId": "abc123def456",
                    },
                },
            },
            {
                "kind": "youtube#playlistItem",
                "etag": "yyyy",
                "id": "playlistItem2",
                "snippet": {
                    "publishedAt": "2026-03-10T14:30:00Z",
                    "title": "My Favorite Pasta Recipe",
                    "description": "Quick and easy weeknight pasta.",
                    "thumbnails": {
                        "default": {"url": "https://i.ytimg.com/vi/xyz789/default.jpg"},
                        "high": {"url": "https://i.ytimg.com/vi/xyz789/hqdefault.jpg"},
                    },
                    "resourceId": {
                        "kind": "youtube#video",
                        "videoId": "xyz789uvw012",
                    },
                },
            },
        ]
    }


@pytest.fixture
def video_details_response():
    """Mock response for GET /videos?part=snippet,statistics."""
    return {
        "items": [
            {
                "kind": "youtube#video",
                "etag": "xxxx",
                "id": "abc123def456",
                "snippet": {
                    "publishedAt": "2026-03-25T10:00:00Z",
                    "title": "How to Make the Perfect Cup of Coffee",
                    "description": "In this video I walk you through my morning coffee ritual.",
                    "tags": ["coffee", "morning routine", "lifestyle"],
                    "thumbnails": {
                        "default": {"url": "https://i.ytimg.com/vi/abc123/default.jpg"},
                        "high": {"url": "https://i.ytimg.com/vi/abc123/hqdefault.jpg"},
                        "maxres": {"url": "https://i.ytimg.com/vi/abc123/maxresdefault.jpg"},
                    },
                },
                "statistics": {
                    "viewCount": "15234",
                    "likeCount": "892",
                    "commentCount": "67",
                },
            }
        ]
    }


@pytest.fixture
def comments_response():
    """Mock response for GET /commentThreads."""
    return {
        "items": [
            {
                "kind": "youtube#commentThread",
                "etag": "xxxx",
                "id": "thread1",
                "snippet": {
                    "topLevelComment": {
                        "kind": "youtube#comment",
                        "etag": "xxxx",
                        "id": "comment1",
                        "snippet": {
                            "textDisplay": "This is so helpful, thanks!",
                            "authorDisplayName": "CoffeeFan",
                            "likeCount": 12,
                            "publishedAt": "2026-03-26T08:00:00Z",
                        },
                    }
                },
            },
            {
                "kind": "youtube#commentThread",
                "etag": "yyyy",
                "id": "thread2",
                "snippet": {
                    "topLevelComment": {
                        "kind": "youtube#comment",
                        "etag": "yyyy",
                        "id": "comment2",
                        "snippet": {
                            "textDisplay": "What grinder do you use?",
                            "authorDisplayName": "HomeBrewer",
                            "likeCount": 5,
                            "publishedAt": "2026-03-26T09:30:00Z",
                        },
                    }
                },
            },
        ]
    }
