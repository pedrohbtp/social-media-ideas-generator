from unittest.mock import MagicMock

import pytest
import requests

from youtube_tool import YouTubeTool
from tests.conftest import _make_response


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_session(*responses) -> MagicMock:
    """Return a session mock that yields responses in order."""
    session = MagicMock(spec=requests.Session)
    session.get.side_effect = [_make_response(r) for r in responses]
    return session


def _make_error_session(status_code: int = 400) -> MagicMock:
    session = MagicMock(spec=requests.Session)
    session.get.return_value = _make_response({}, status_code=status_code)
    return session


# ---------------------------------------------------------------------------
# Tests: list_videos
# ---------------------------------------------------------------------------

class TestListVideos:
    def test_list_videos_returns_normalized_videos(
        self, channel_response, playlist_items_response
    ):
        tool = YouTubeTool(
            api_key="fake_key",
            channel_id="UCtest123",
            session=_make_session(channel_response, playlist_items_response),
        )

        result = tool.list_videos(max_results=10)

        assert result["channel_id"] == "UCtest123"
        assert result["total_returned"] == 2
        video = result["videos"][0]
        assert video["video_id"] == "abc123def456"
        assert video["title"] == "How to Make the Perfect Cup of Coffee"
        assert "description" in video
        assert "published_at" in video
        assert "thumbnail_url" in video

    def test_list_videos_respects_max_results(
        self, channel_response, playlist_items_response
    ):
        session = _make_session(channel_response, playlist_items_response)
        tool = YouTubeTool(api_key="fake_key", channel_id="UCtest123", session=session)

        tool.list_videos(max_results=5)

        # Second call is the playlistItems request
        playlist_call_params = session.get.call_args_list[1][1]["params"]
        assert playlist_call_params["maxResults"] == 5

    def test_list_videos_raises_on_http_error(self):
        tool = YouTubeTool(
            api_key="fake_key",
            channel_id="UCtest123",
            session=_make_error_session(403),
        )
        with pytest.raises(requests.HTTPError):
            tool.list_videos()

    def test_list_videos_raises_when_channel_not_found(self):
        tool = YouTubeTool(
            api_key="fake_key",
            channel_id="UCtest123",
            session=_make_session({"items": []}),
        )
        with pytest.raises(ValueError, match="Channel not found"):
            tool.list_videos()


# ---------------------------------------------------------------------------
# Tests: get_video_details
# ---------------------------------------------------------------------------

class TestGetVideoDetails:
    def test_get_video_details_returns_statistics(self, video_details_response):
        tool = YouTubeTool(
            api_key="fake_key",
            channel_id="UCtest123",
            session=_make_session(video_details_response),
        )

        result = tool.get_video_details("abc123def456")

        assert result["video_id"] == "abc123def456"
        assert result["title"] == "How to Make the Perfect Cup of Coffee"
        assert result["view_count"] == 15234
        assert result["like_count"] == 892
        assert result["comment_count"] == 67
        assert result["tags"] == ["coffee", "morning routine", "lifestyle"]
        assert "maxresdefault.jpg" in result["thumbnail_url"]

    def test_get_video_details_returns_empty_for_unknown_video(self):
        tool = YouTubeTool(
            api_key="fake_key",
            channel_id="UCtest123",
            session=_make_session({"items": []}),
        )
        result = tool.get_video_details("nonexistent")
        assert result == {}

    def test_get_video_details_raises_on_http_error(self):
        tool = YouTubeTool(
            api_key="fake_key",
            channel_id="UCtest123",
            session=_make_error_session(400),
        )
        with pytest.raises(requests.HTTPError):
            tool.get_video_details("abc123")


# ---------------------------------------------------------------------------
# Tests: get_video_comments
# ---------------------------------------------------------------------------

class TestGetVideoComments:
    def test_get_video_comments_returns_normalized_comments(self, comments_response):
        tool = YouTubeTool(
            api_key="fake_key",
            channel_id="UCtest123",
            session=_make_session(comments_response),
        )

        result = tool.get_video_comments("abc123def456")

        assert result["video_id"] == "abc123def456"
        assert result["total_returned"] == 2
        comment = result["comments"][0]
        assert comment["author"] == "CoffeeFan"
        assert comment["text"] == "This is so helpful, thanks!"
        assert comment["like_count"] == 12
        assert "published_at" in comment

    def test_get_video_comments_respects_max_results(self, comments_response):
        session = _make_session(comments_response)
        tool = YouTubeTool(api_key="fake_key", channel_id="UCtest123", session=session)

        tool.get_video_comments("abc123def456", max_results=5)

        params = session.get.call_args[1]["params"]
        assert params["maxResults"] == 5

    def test_get_video_comments_raises_on_http_error(self):
        tool = YouTubeTool(
            api_key="fake_key",
            channel_id="UCtest123",
            session=_make_error_session(403),
        )
        with pytest.raises(requests.HTTPError):
            tool.get_video_comments("abc123")
