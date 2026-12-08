"""Tests for the audit trail and the fail-closed rate limiter."""

import asyncio
import sqlite3
import time

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from src.app.governance import RateLimitExceededError, SlidingWindowRateLimiter
from src.config.settings import settings
from src.server import create_mcp_server


def test_limiter_allows_up_to_limit_then_fails_closed():
    limiter = SlidingWindowRateLimiter(requests_per_minute=2)
    limiter.check("agent-1")
    limiter.check("agent-1")
    with pytest.raises(RateLimitExceededError):
        limiter.check("agent-1")
    limiter.check("agent-2")


def test_limiter_window_expires():
    limiter = SlidingWindowRateLimiter(requests_per_minute=1, window_seconds=0.01)
    limiter.check("agent-1")
    with pytest.raises(RateLimitExceededError):
        limiter.check("agent-1")
    time.sleep(0.02)
    limiter.check("agent-1")


def test_zero_limit_disables_limiter():
    limiter = SlidingWindowRateLimiter(requests_per_minute=0)
    for _ in range(100):
        limiter.check("agent-1")


def test_audit_trail_records_success_and_rate_limit(audit_db, monkeypatch):
    monkeypatch.setattr(settings, "rate_limit_requests_per_minute", 1)

    async def scenario() -> None:
        async with Client(create_mcp_server()) as client:
            await client.call_tool("research_protocols", {"query": "x402"})
            with pytest.raises(ToolError):
                await client.call_tool("research_protocols", {"query": "x402"})

    asyncio.run(scenario())

    con = sqlite3.connect(audit_db)
    outcomes = [row[0] for row in con.execute("SELECT outcome FROM tool_calls ORDER BY id")]
    con.close()
    assert outcomes == ["success", "rate_limited"]


def test_first_breach_is_audited_on_a_fresh_host(audit_db, monkeypatch):
    # Regression: a 0.0 sentinel skipped the first breach audit whenever the
    # monotonic clock was younger than the window (freshly booted CI runners,
    # new containers).
    import src.app.governance as governance

    monkeypatch.setattr(governance.time, "monotonic", lambda: 5.0)
    monkeypatch.setattr(settings, "rate_limit_requests_per_minute", 1)

    async def scenario() -> None:
        async with Client(create_mcp_server()) as client:
            await client.call_tool("research_protocols", {"query": "x402"})
            with pytest.raises(ToolError):
                await client.call_tool("research_protocols", {"query": "x402"})

    asyncio.run(scenario())

    con = sqlite3.connect(audit_db)
    outcomes = [row[0] for row in con.execute("SELECT outcome FROM tool_calls ORDER BY id")]
    con.close()
    assert outcomes == ["success", "rate_limited"]
