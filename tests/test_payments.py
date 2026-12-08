"""Tests for x402 payment gating."""

import asyncio
import json

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from src.app.payments import build_payment_requirements, usdc_to_base_units
from src.config.settings import settings
from src.server import create_mcp_server


def test_usdc_conversion():
    assert usdc_to_base_units("0.01") == "10000"
    assert usdc_to_base_units("1") == "1000000"


def test_usdc_conversion_rejects_sub_unit_amounts():
    with pytest.raises(ValueError):
        usdc_to_base_units("0.0000001")


def test_payment_requirements_shape(monkeypatch):
    monkeypatch.setattr(settings, "x402_pay_to", "0xwallet")
    monkeypatch.setattr(settings, "x402_network", "base")
    requirements = build_payment_requirements("get_security_recommendations")
    assert requirements["scheme"] == "exact"
    assert requirements["maxAmountRequired"] == "10000"
    assert requirements["payTo"] == "0xwallet"
    assert requirements["resource"].endswith("get_security_recommendations")


def test_paid_tool_requires_payment_while_free_tools_run(audit_db, monkeypatch):
    monkeypatch.setattr(settings, "x402_enabled", True)
    monkeypatch.setattr(settings, "x402_pay_to", "0xwallet")

    async def scenario() -> None:
        async with Client(create_mcp_server()) as client:
            with pytest.raises(ToolError) as excinfo:
                await client.call_tool("get_security_recommendations", {"protocol_id": "x402"})
            payload = json.loads(str(excinfo.value))
            assert payload["error"]["code"] == "payment_required"
            assert payload["error"]["details"]["payment_requirements"]["maxAmountRequired"] == "10000"

            result = await client.call_tool("research_protocols", {"query": "x402"})
            assert result.data["match_count"] >= 1

    asyncio.run(scenario())
