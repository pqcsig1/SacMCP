"""YouTube transcription tool."""

from typing import Any

from ..app.errors import tool_error
from ..app.youtube import get_video_id, transcribe_video
from ..config.settings import settings
from ..utils.opik_utils import trace_tool


@trace_tool
async def transcribe_youtube(url: str, timestamp: int = 30, max_chars: int = 12000) -> dict[str, Any]:
    """Transcribe a public YouTube video, useful for protocol talks and explainer videos.

    Args:
        url: Public YouTube URL (youtube.com/watch?v=... or youtu.be/...).
        timestamp: Interval in seconds between timestamp markers, between 1 and 3600.
        max_chars: Maximum transcript characters to return, between 1 and 100000.

    Returns:
        The transcript plus video metadata, or a structured error explaining what went wrong.
    """
    video_id = get_video_id(url)
    if not video_id:
        return tool_error("invalid_url", f"not a recognizable YouTube URL: '{url}'")
    if not 1 <= timestamp <= 3600:
        return tool_error("invalid_argument", "timestamp must be between 1 and 3600 seconds", video_id=video_id)
    if not 1 <= max_chars <= 100_000:
        return tool_error("invalid_argument", "max_chars must be between 1 and 100000", video_id=video_id)
    if not settings.google_api_key:
        return tool_error(
            "missing_key", "GOOGLE_API_KEY not set; YouTube transcription requires Gemini.", video_id=video_id
        )
    try:
        transcript = await transcribe_video(url, timestamp)
    except Exception as exc:
        return tool_error("transcription_failed", str(exc), video_id=video_id)
    return {
        "url": url,
        "video_id": video_id,
        "transcript": transcript[:max_chars],
        "truncated": len(transcript) > max_chars,
    }
