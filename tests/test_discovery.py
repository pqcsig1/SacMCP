"""Tests for the discovery routes."""

from starlette.testclient import TestClient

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


def test_no_invented_well_known_files():
    response = _client().get("/.well-known/mcp.json")
    assert response.status_code == 404
