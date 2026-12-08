"""Read-only resources exposing the protocol catalog and the MCP hardening guide."""

import json

from ..app.catalog import load_guidance, load_protocols


def protocol_catalog() -> str:
    """Full protocol catalog as JSON."""
    return json.dumps({"protocols": load_protocols()}, indent=2)


def mcp_hardening_guide() -> str:
    """Baseline secure-by-design controls rendered as a markdown guide."""
    guidance = load_guidance()
    lines = ["# Secure MCP Server: Baseline Hardening Guide", ""]
    for control in guidance["baseline_controls"]:
        lines.append(f"## {control['title']}")
        lines.append(control["guidance"])
        lines.append("")
    lines.append("## Pre-launch checklist")
    lines.append("")
    for control in guidance["baseline_controls"]:
        lines.append(f"- [ ] {control['title']}")
    return "\n".join(lines)
