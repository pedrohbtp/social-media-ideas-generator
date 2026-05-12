# Social Media Ideas Generator

An MCP (Model Context Protocol) server that connects Claude to Instagram and
YouTube, enabling AI-assisted content ideation and analytics for creator workflows.

## What It Does

- Fetches Instagram post performance data via the Meta Graph API (captions, likes, comments, timestamps)
- Retrieves YouTube channel videos, detailed statistics, and comments via the YouTube Data API v3
- Exposes both as MCP tools usable from Claude Desktop or Claude Code
- Enables AI-assisted content strategy for social media creators

## Use Case

Built to automate content ideation and performance analysis workflows for a
fashion creator brand — reducing manual research time and enabling data-driven
content decisions.

## Tech Stack

- Python 3.14
- MCP SDK (`mcp[cli]`)
- Meta Graph API (Instagram)
- YouTube Data API v3

## Project Structure

Each platform is a self-contained MCP server with its own dependencies:

```
tools/
  instagram/    # MCP server exposing get_instagram_posts
  youtube/      # MCP server exposing list_youtube_videos, get_youtube_video_details, get_youtube_video_comments
.claude/
  commands/
    post-ideas.md   # /post-ideas slash command for Claude Code
```

## Setup

### Prerequisites

- Python 3.14
- [uv](https://docs.astral.sh/uv/) package manager
- Meta Graph API credentials (Instagram Business or Creator account linked to a Meta App)
- YouTube Data API v3 credentials (Google Cloud Console)

### Installation

Each tool manages its own dependencies via `uv`. Install from each tool directory:

```bash
cd tools/instagram && uv sync
cd tools/youtube && uv sync
```

### Configuration

**Instagram** — create `tools/instagram/.env` from the example:

```bash
cp tools/instagram/.env.example tools/instagram/.env
```

Set your token (valid 60 days, obtained via Meta Developer Portal — requires `instagram_basic` permission):

```
INSTAGRAM_ACCESS_TOKEN=your_token_here
```

**YouTube** — create `tools/youtube/.env` from the example:

```bash
cp tools/youtube/.env.example tools/youtube/.env
```

Set your API key and channel ID (API key from Google Cloud Console with YouTube Data API v3 enabled; channel ID from YouTube Studio → Settings → Channel → Advanced):

```
YOUTUBE_API_KEY=your_api_key_here
YOUTUBE_CHANNEL_ID=your_channel_id_here
```

## Usage With Claude

### Claude Desktop

Add each server to your Claude Desktop `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "instagram": {
      "command": "uv",
      "args": ["run", "mcp_server.py"],
      "cwd": "/path/to/tools/instagram",
      "env": {
        "INSTAGRAM_ACCESS_TOKEN": "your_token_here"
      }
    },
    "youtube": {
      "command": "uv",
      "args": ["run", "mcp_server.py"],
      "cwd": "/path/to/tools/youtube",
      "env": {
        "YOUTUBE_API_KEY": "your_key_here",
        "YOUTUBE_CHANNEL_ID": "your_channel_id_here"
      }
    }
  }
}
```

### Available MCP Tools

**Instagram**
- `get_instagram_posts` — fetch recent posts with captions, like/comment counts, timestamps, and optionally full comment text (`days_back`, `limit`, `include_comments`)

**YouTube**
- `list_youtube_videos` — list most recent videos from the channel (`max_results`)
- `get_youtube_video_details` — view count, like count, comment count, tags, and description for a specific video (`video_id`)
- `get_youtube_video_comments` — top-level comments ordered by relevance (`video_id`, `max_results`)

### Claude Code Slash Command

With the Instagram MCP server running, use the `/post-ideas` command in Claude Code:

```
/post-ideas
```

This fetches the last 7 days of Instagram posts (including comments), identifies top-performing content, and recommends 3–5 data-driven post ideas with hooks and hashtags.

## Author

Pedro Borges Torres  
[pedro-torres.com](https://www.pedro-torres.com)
