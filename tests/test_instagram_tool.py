import json
from unittest.mock import MagicMock

import pytest
import requests

from instagram_tool import InstagramTool


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_session_mock(api_response: dict, status_code: int = 200) -> MagicMock:
    """Return a requests.Session mock whose .get() returns a fake response."""
    mock_response = MagicMock()
    mock_response.status_code = status_code
    mock_response.json.return_value = api_response
    if status_code >= 400:
        mock_response.raise_for_status.side_effect = requests.HTTPError(
            response=mock_response
        )
    else:
        mock_response.raise_for_status.return_value = None

    mock_session = MagicMock(spec=requests.Session)
    mock_session.get.return_value = mock_response
    return mock_session


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestGetSchema:
    def test_get_schema_is_valid(self):
        tool = InstagramTool(access_token="fake-token")
        schema = tool.get_schema()

        assert schema["name"] == "get_instagram_posts"
        assert "description" in schema
        assert "input_schema" in schema
        props = schema["input_schema"]["properties"]
        assert props["days_back"]["type"] == "integer"
        assert props["limit"]["type"] == "integer"


class TestExecute:
    def test_execute_returns_normalized_posts(self, sample_api_response):
        session = _make_session_mock(sample_api_response)
        tool = InstagramTool(access_token="fake-token", session=session)

        result = tool.execute(days_back=7, limit=10)

        assert "posts" in result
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
        session = _make_session_mock(sample_api_response)
        tool = InstagramTool(access_token="fake-token", session=session)

        # days_back=7 should include the recent post (1 day old) but exclude the old one (8 days old)
        result = tool.execute(days_back=7)

        assert result["total_returned"] == 1
        assert result["posts"][0]["id"] == "111111111111111"

    def test_execute_handles_missing_caption(self, sample_api_response):
        sample_api_response["data"][0]["caption"] = None
        session = _make_session_mock(sample_api_response)
        tool = InstagramTool(access_token="fake-token", session=session)

        result = tool.execute(days_back=7)

        assert result["posts"][0]["caption"] == ""

    def test_execute_raises_on_http_error(self):
        session = _make_session_mock({}, status_code=400)
        tool = InstagramTool(access_token="fake-token", session=session)

        with pytest.raises(requests.HTTPError):
            tool.execute()

    def test_execute_passes_limit_to_api(self, sample_api_response):
        session = _make_session_mock(sample_api_response)
        tool = InstagramTool(access_token="fake-token", session=session)

        tool.execute(limit=5)

        call_kwargs = session.get.call_args
        params = call_kwargs[1]["params"] if "params" in call_kwargs[1] else call_kwargs[0][1]
        assert params["limit"] == 5
