"""Tests for the registered MCP capability surface and the workflow prompt."""

import asyncio

import pytest
from fastmcp import Client

from src.prompts.protocol_selection_workflow import protocol_selection_workflow
from src.server import create_mcp_server


def test_capability_surface():
    async def scenario() -> None:
        async with Client(create_mcp_server()) as client:
            tools = {t.name for t in await client.list_tools()}
            resources = {str(r.uri) for r in await client.list_resources()}
            prompts = {p.name for p in await client.list_prompts()}
            assert tools == {
                "research_protocols",
                "select_protocol",
                "get_security_recommendations",
                "transcribe_youtube",
            }
            assert "protocol://catalog" in resources
            assert "guide://mcp-hardening" in resources
            assert prompts == {"protocol_selection_workflow"}

    asyncio.run(scenario())


def test_unknown_protocol_returns_valid_ids(audit_db):
    async def scenario() -> None:
        async with Client(create_mcp_server()) as client:
            result = await client.call_tool("get_security_recommendations", {"protocol_id": "nope"})
            error = result.data["error"]
            assert error["code"] == "unknown_protocol"
            assert "x402" in error["details"]["valid_protocol_ids"]

    asyncio.run(scenario())


def test_workflow_prompt_modes():
    interactive = protocol_selection_workflow("agent checkout")
    autonomous = protocol_selection_workflow("agent checkout", mode="autonomous")
    assert "WAIT" in interactive
    assert "WAIT" not in autonomous
    assert "x402" in autonomous
    with pytest.raises(ValueError):
        protocol_selection_workflow(mode="yolo")


def test_research_reports_when_nothing_matches(audit_db):
    async def scenario() -> None:
        async with Client(create_mcp_server()) as client:
            result = await client.call_tool("research_protocols", {"query": "quantum knitting"})
            assert result.data["match_count"] == 0
            assert "include_web" in result.data["note"]

            hit = await client.call_tool("research_protocols", {"query": "inference & gateways"})
            assert hit.data["match_count"] >= 1
            assert "note" not in hit.data

    asyncio.run(scenario())
