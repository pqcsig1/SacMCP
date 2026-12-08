"""YouTube transcription through Gemini's native video understanding."""

import asyncio
import logging
from urllib.parse import parse_qs, urlparse

from google.genai import errors, types

from ..config.settings import settings
from ..utils.opik_utils import trace_llm

logger = logging.getLogger(__name__)

TRANSCRIPTION_PROMPT = (
    "Transcribe this video accurately. Insert a timestamp marker every {timestamp} seconds. "
    "Return plain text only, no commentary."
)

MAX_ATTEMPTS = 3

# Hosts are matched exactly so lookalike domains cannot slip a URL to the model.
ALLOWED_HOSTS = frozenset({"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be"})


def get_video_id(url: str) -> str | None:
    """Extract the YouTube video id from an exact youtube.com or youtu.be URL.

    Only http(s) URLs on the allowlisted hosts are accepted.
    """
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or parsed.netloc.lower() not in ALLOWED_HOSTS:
        return None
    if parsed.netloc.lower() == "youtu.be":
        return parsed.path.lstrip("/") or None
    return parse_qs(parsed.query).get("v", [None])[0]


@trace_llm
async def transcribe_video(url: str, timestamp: int = 30) -> str:
    """Transcribe a public YouTube video with Gemini, retrying transient server errors."""
    if not settings.google_api_key:
        raise RuntimeError("GOOGLE_API_KEY not set; YouTube transcription requires Gemini.")
    from google import genai

    client = genai.Client(api_key=settings.google_api_key.get_secret_value())
    parts = [
        # Gemini reads the video straight from the public URL; no download step.
        types.Part.from_uri(file_uri=url, mime_type="video/mp4"),
        types.Part(text=TRANSCRIPTION_PROMPT.format(timestamp=timestamp)),
    ]
    last_error: Exception | None = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = await client.aio.models.generate_content(
                model=settings.youtube_transcription_model,
                contents=types.Content(role="user", parts=parts),
            )
            return (response.text or "").strip()
        except errors.ServerError as exc:
            last_error = exc
            logger.warning("Transcription server error for %s (attempt %d/%d)", url, attempt, MAX_ATTEMPTS)
            await asyncio.sleep(2**attempt)
    raise RuntimeError(f"transcription failed after {MAX_ATTEMPTS} attempts: {last_error}")
