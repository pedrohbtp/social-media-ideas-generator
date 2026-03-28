from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest
import requests


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S+0000")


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
def sample_api_response():
    """Two posts: one from yesterday (recent), one from 8 days ago (old)."""
    now = datetime.now(timezone.utc)
    recent = now - timedelta(days=1)
    old = now - timedelta(days=8)

    return {
        "data": [
            {
                "id": "111111111111111",
                "caption": "Morning coffee ritual ☕ #coffee #morningroutine",
                "like_count": 247,
                "comments_count": 18,
                "timestamp": _iso(recent),
                "media_type": "IMAGE",
                "permalink": "https://www.instagram.com/p/ABC123/",
            },
            {
                "id": "222222222222222",
                "caption": "Tried a new recipe today 🍜 #cooking",
                "like_count": 89,
                "comments_count": 5,
                "timestamp": _iso(old),
                "media_type": "IMAGE",
                "permalink": "https://www.instagram.com/p/DEF456/",
            },
        ],
        "paging": {"cursors": {"before": "xxx", "after": "yyy"}},
    }


@pytest.fixture
def sample_comments_response():
    """Realistic comments API response for a single post."""
    return {
        "data": [
            {
                "id": "17858893269000001",
                "text": "This looks amazing! ☕",
                "timestamp": "2026-03-27T09:15:00+0000",
                "username": "coffeelover99",
            },
            {
                "id": "17858893269000002",
                "text": "Where did you get that mug?",
                "timestamp": "2026-03-27T10:30:00+0000",
                "username": "mugcollector",
            },
        ]
    }
