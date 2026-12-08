"""Best-effort audit writes for MCP tool calls."""

import hashlib
import json
import logging

from ..db.models import ToolCall
from ..db.session import get_session_factory

logger = logging.getLogger(__name__)


def args_digest(arguments: dict | None) -> str | None:
    """Return a SHA-256 digest of the call arguments, or None when there are none."""
    if not arguments:
        return None
    canonical = json.dumps(arguments, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode()).hexdigest()


async def record_tool_call(
    *,
    agent_id: str,
    tool_name: str,
    outcome: str,
    duration_ms: int = 0,
    digest: str | None = None,
    error: str | None = None,
    payment_ref: str | None = None,
) -> None:
    """Write one audit row. Failures are logged, never raised: auditing must not take tools offline."""
    try:
        async with get_session_factory()() as session:
            session.add(
                ToolCall(
                    agent_id=agent_id,
                    tool_name=tool_name,
                    outcome=outcome,
                    duration_ms=duration_ms,
                    args_digest=digest,
                    error=error[:500] if error else None,
                    payment_ref=payment_ref,
                )
            )
            await session.commit()
    except Exception:
        logger.exception("audit write failed for tool %s", tool_name)
