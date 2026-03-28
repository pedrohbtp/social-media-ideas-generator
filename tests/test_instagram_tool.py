from unittest.mock import MagicMock, call

import pytest
import requests

from instagram_tool import InstagramTool
from tests.conftest import _make_response


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_session(posts_response: dict, comments_response: dict | None = None) -> MagicMock:
    """Return a session mock.

    If comments_response is provided, the session returns the posts response on
    the first .get() call and the comments response on every subsequent call.
    """
    session = MagicMock(spec=requests.Session)
    if comments_response is not None:
        session.get.side_effect = [
            _make_response(posts_response),
            _make_response(comments_response),
        ]
    else:
        session.get.return_value = _make_response(posts_response)
    return session


def _make_error_session(status_code: int = 400) -> MagicMock:
    session = MagicMock(spec=requests.Session)
    session.get.return_value = _make_response({}, status_code=status_code)
    return session


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestGetSchema:
    def test_get_schema_is_valid(self):
        schema = InstagramTool(access_token="fake").get_schema()

        assert schema["name"] == "get_instagram_posts"
        assert "description" in schema
        assert "input_schema" in schema
        props = schema["input_schema"]["properties"]
        assert props["days_back"]["type"] == "integer"
        assert props["limit"]["type"] == "integer"
        assert props["include_comments"]["type"] == "boolean"


class TestExecute:
    def test_execute_returns_normalized_posts(self, sample_api_response):
        tool = InstagramTool(access_token="fake", session=_make_session(sample_api_response))

        result = tool.execute(days_back=7, limit=10, include_comments=False)

        assert result["days_back"] == 7
        post = result["posts"][0]
        assert post["id"] == "111111111111111"
        assert post["caption"] == "Morning coffee ritual ☕ #coffee #morningroutine"
        assert post["like_count"] == 247
        assert post["comments_count"] == 18
        assert post["media_type"] == "IMAGE"
        assert "permalink" in post
        assert "timestamp" in post

    def test_execute_filters_old_posts(self, sample_api_response):
        tool = InstagramTool(access_token="fake", session=_make_session(sample_api_response))

        result = tool.execute(days_back=7, include_comments=False)

        assert result["total_returned"] == 1
        assert result["posts"][0]["id"] == "111111111111111"

    def test_execute_handles_missing_caption(self, sample_api_response):
        sample_api_response["data"][0]["caption"] = None
        tool = InstagramTool(access_token="fake", session=_make_session(sample_api_response))

        result = tool.execute(days_back=7, include_comments=False)

        assert result["posts"][0]["caption"] == ""

    def test_execute_raises_on_http_error(self):
        tool = InstagramTool(access_token="fake", session=_make_error_session(400))

        with pytest.raises(requests.HTTPError):
            tool.execute()

    def test_execute_passes_limit_to_api(self, sample_api_response):
        session = _make_session(sample_api_response)
        tool = InstagramTool(access_token="fake", session=session)

        tool.execute(limit=5, include_comments=False)

        params = session.get.call_args[1]["params"]
        assert params["limit"] == 5

    def test_execute_fetches_comments_for_each_post(
        self, sample_api_response, sample_comments_response
    ):
        # Only the recent post passes the days_back=7 filter, so one comments call expected
        session = _make_session(sample_api_response, comments_response=sample_comments_response)
        tool = InstagramTool(access_token="fake", session=session)

        result = tool.execute(days_back=7, include_comments=True)

        post = result["posts"][0]
        assert "comments" in post
        assert len(post["comments"]) == 2
        assert post["comments"][0]["text"] == "This looks amazing! ☕"
        assert post["comments"][0]["username"] == "coffeelover99"
        assert post["comments"][1]["text"] == "Where did you get that mug?"

    def test_execute_skips_comments_when_disabled(self, sample_api_response):
        session = _make_session(sample_api_response)
        tool = InstagramTool(access_token="fake", session=session)

        result = tool.execute(days_back=7, include_comments=False)

        # Only one GET call (the media list), no comments endpoints hit
        assert session.get.call_count == 1
        assert "comments" not in result["posts"][0]
