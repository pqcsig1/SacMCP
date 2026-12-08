"""Secure-by-design recommendation tool."""

from typing import Any

from ..app.catalog import get_protocol, get_protocol_summary, load_guidance, load_protocols
from ..app.errors import tool_error
from ..utils.opik_utils import trace_tool


@trace_tool
def get_security_recommendations(protocol_id: str) -> dict[str, Any]:
    """Get secure-by-design guidance for a selected agentic commerce protocol.

    Returns the protocol profile, the baseline controls it should prioritize, and
    protocol-specific hardening notes. Call this only after the user confirms a
    protocol selection.

    Args:
        protocol_id: Protocol id from the catalog: mcp, acp, ucp, ap2, tacp, x402, mpp, or a2a.

    Returns:
        Priority controls, all baseline controls, and protocol-specific notes.
    """
    protocol = get_protocol(protocol_id)
    if protocol is None:
        return tool_error(
            "unknown_protocol",
            f"unknown protocol '{protocol_id}'",
            valid_protocol_ids=[p["id"] for p in load_protocols()],
        )
    guidance = load_guidance()
    entry = guidance["protocols"].get(protocol["id"], {})
    focused = set(entry.get("focus", []))
    controls = [
        {
            "id": control["id"],
            "title": control["title"],
            "guidance": control["guidance"],
            "priority": "focus" if control["id"] in focused else "baseline",
        }
        for control in guidance["baseline_controls"]
    ]
    return {
        "protocol": get_protocol_summary(protocol),
        "priority_controls": [c["id"] for c in controls if c["priority"] == "focus"],
        "controls": controls,
        "protocol_notes": entry.get("notes", []),
    }
