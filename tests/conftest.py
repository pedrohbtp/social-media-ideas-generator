from datetime import datetime, timedelta, timezone

import pytest


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S+0000")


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
