"""Tests for YouTube URL validation."""

from src.app.youtube import get_video_id


def test_extracts_video_id_from_watching_and_short_urls():
    assert get_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert get_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_rejects_lookalike_hosts_and_non_http_schemes():
    assert get_video_id("https://evil-youtube.com/watch?v=x") is None
    assert get_video_id("https://youtube.com.evil.example/watch?v=x") is None
    assert get_video_id("ftp://youtube.com/watch?v=x") is None
