"""Tests for Tavily result normalization."""

from src.app.web_discovery import normalize_tavily

KNOWN = ["MCP", "ACP", "UCP", "AP2", "TACP", "x402"]


def test_flags_known_protocol_mentions_with_word_boundaries():
    response = {
        "results": [
            {"title": "TACP trust overlay explained", "url": "https://example.com/a", "content": "Forter signal layer"},
            {"title": "ACP checkout spec", "url": "https://example.com/b", "content": "delegated payment"},
        ]
    }
    results = normalize_tavily(response, KNOWN)
    assert results[0]["known_protocol_mentions"] == ["TACP"]
    assert results[1]["known_protocol_mentions"] == ["ACP"]


def test_drops_results_without_url_or_content():
    response = {
        "results": [
            {"title": "x", "url": "", "content": "y"},
            {"title": "z", "url": "https://example.com", "content": ""},
        ]
    }
    assert normalize_tavily(response, KNOWN) == []


def test_strips_hidden_characters_and_caps_length():
    response = {"results": [{"title": "t", "url": "https://example.com", "content": "a" * 2500 + "\u200b"}]}
    results = normalize_tavily(response, KNOWN)
    assert len(results[0]["content"]) == 2000
    assert results[0]["content_truncated"] is True
    assert "\u200b" not in results[0]["content"]


def test_marks_short_content_as_not_truncated():
    response = {"results": [{"title": "t", "url": "https://example.com", "content": "short"}]}
    results = normalize_tavily(response, KNOWN)
    assert results[0]["content_truncated"] is False
