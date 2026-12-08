"""Tests for the discovery routes."""

import re

from starlette.testclient import TestClient

from src.config.settings import settings
from src.server import create_mcp_server


def _client() -> TestClient:
    return TestClient(create_mcp_server().http_app())


def test_llms_txt_is_served_and_teaches_the_protocols():
    response = _client().get("/llms.txt")
    assert response.status_code == 200
    assert "research_protocols" in response.text
    assert "Machine Payments Protocol" in response.text
    assert "who, what, where, how" in response.text.lower()
    assert "How agents use this server" in response.text
    assert "payment_required" in response.text


def test_agent_card_declares_identity_and_skills():
    response = _client().get("/.well-known/agent-card.json")
    assert response.status_code == 200
    card = response.json()
    assert card["name"] == "SAC Agent"
    assert card["provider"]["organization"] == "pqcsig1"
    assert {skill["id"] for skill in card["skills"]} == {
        "research_protocols",
        "select_protocol",
        "get_security_recommendations",
        "transcribe_youtube",
    }
    research = next(s for s in card["skills"] if s["id"] == "research_protocols")
    assert any("query=" in example for example in research["examples"])


def test_server_card_follows_sep_2127():
    response = _client().get("/mcp/server-card")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/mcp-server-card+json"
    assert response.headers["cache-control"] == "public, max-age=3600"
    assert response.headers["access-control-allow-origin"] == "*"
    card = response.json()
    assert card["$schema"] == "https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json"
    assert re.fullmatch(r"[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+", card["name"])
    assert len(card["description"]) <= 100
    # The card must not contradict the runtime serverInfo version.
    assert card["version"] == settings.version
    (remote,) = card["remotes"]
    assert remote["type"] == "streamable-http"
    assert remote["url"].endswith("/mcp")
    # Primitives stay runtime-only; a static card must not advertise them.
    assert not {"tools", "resources", "prompts", "capabilities"} & card.keys()


def test_server_card_revalidates_with_etag():
    client = _client()
    first = client.get("/mcp/server-card")
    etag = first.headers["etag"]
    assert etag
    revalidated = client.get("/mcp/server-card", headers={"If-None-Match": etag})
    assert revalidated.status_code == 304
    assert revalidated.headers["etag"] == etag


def test_ai_catalog_points_at_the_server_card():
    response = _client().get("/.well-known/ai-catalog.json")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/ai-catalog+json"
    catalog = response.json()
    assert catalog["specVersion"] == "1.0"
    (entry,) = catalog["entries"]
    assert entry["type"] == "application/mcp-server-card+json"
    assert entry["url"].endswith("/mcp/server-card")


def test_unspecified_well_known_mcp_json_is_not_served():
    response = _client().get("/.well-known/mcp.json")
    assert response.status_code == 404
