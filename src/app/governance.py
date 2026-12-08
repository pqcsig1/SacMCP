"""Tool-call governance: audit trail plus fail-closed per-agent rate limiting."""

import logging
import time
from collections import defaultdict, deque

from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_http_headers
from fastmcp.server.middleware import Middleware, MiddlewareContext

from .audit import args_digest, record_tool_call

logger = logging.getLogger(__name__)

ANONYMOUS_AGENT = "anonymous"


class RateLimitExceededError(Exception):
    """Raised when an agent exceeds its request budget for the current window."""


class SlidingWindowRateLimiter:
    """In-memory sliding-window limiter keyed by agent identity.

    Scope is a single server instance; put a shared store behind it before running
    multiple replicas.
    """

    def __init__(self, requests_per_minute: int = 60, window_seconds: float = 60.0) -> None:
        self.limit = requests_per_minute
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        """Record one request for the key, or raise when the window budget is spent."""
        if self.limit <= 0:
            return
        now = time.monotonic()
        hits = self._hits[key]
        while hits and now - hits[0] >= self.window_seconds:
            hits.popleft()
        if len(hits) >= self.limit:
            raise RateLimitExceededError(
                f"rate limit exceeded for agent '{key}': {self.limit} requests per "
                f"{int(self.window_seconds)}s window. Retry later."
            )
        hits.append(now)

    def reset(self) -> None:
        """Clear all recorded hits."""
        self._hits.clear()


def current_agent_id() -> str:
    """Identify the calling agent from request headers, falling back to anonymous."""
    try:
        headers = get_http_headers()
    except Exception:
        return ANONYMOUS_AGENT
    value = headers.get("x-agent-id", "").strip()
    return value or ANONYMOUS_AGENT


class ToolCallGovernanceMiddleware(Middleware):
    """Audit every tool call and enforce the per-agent rate limit before it runs.

    Refused calls are still audited, but at most once per agent per window so a
    flooding agent cannot amplify the breach into unbounded audit writes.
    """

    def __init__(self, limiter: SlidingWindowRateLimiter) -> None:
        self.limiter = limiter
        self._last_breach_audit: dict[str, float] = {}

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        tool_name = getattr(context.message, "name", "unknown")
        agent_id = current_agent_id()
        digest = args_digest(getattr(context.message, "arguments", None))
        try:
            self.limiter.check(agent_id)
        except RateLimitExceededError as exc:
            logger.warning("rate limit hit for agent %s on tool %s", agent_id, tool_name)
            # None sentinel: a freshly booted host has a small monotonic clock, so a 0.0
            # default would wrongly skip the first breach audit.
            last_audit = self._last_breach_audit.get(agent_id)
            now = time.monotonic()
            if last_audit is None or now - last_audit >= self.limiter.window_seconds:
                self._last_breach_audit[agent_id] = now
                await record_tool_call(
                    agent_id=agent_id, tool_name=tool_name, outcome="rate_limited", digest=digest, error=str(exc)
                )
            raise ToolError(str(exc)) from exc
        started = time.monotonic()
        try:
            result = await call_next(context)
        except Exception as exc:
            await record_tool_call(
                agent_id=agent_id,
                tool_name=tool_name,
                outcome="error",
                duration_ms=int((time.monotonic() - started) * 1000),
                digest=digest,
                error=str(exc),
            )
            raise
        await record_tool_call(
            agent_id=agent_id,
            tool_name=tool_name,
            outcome="success",
            duration_ms=int((time.monotonic() - started) * 1000),
            digest=digest,
        )
        return result
