"""Five-second protocol selection tool."""

from typing import Any

from ..app.catalog import score_protocols
from ..app.errors import tool_error
from ..utils.opik_utils import trace_tool


@trace_tool
def select_protocol(use_case: str, requirements: str = "") -> dict[str, Any]:
    """Recommend the best agentic commerce protocol for a use case in under five seconds.

    A top score of 0 means nothing in the catalog matched: the payload then
    carries confidence "none" and a note, and the ranking reflects catalog
    order rather than evidence.

    Args:
        use_case: What the agent or engineer wants to build, in plain language.
        requirements: Optional hard constraints, for example
            "signed requests, Stripe ecosystem, on-chain USDC settlement".

    Returns:
        Ranked recommendation with a top pick, runners-up, and the reasons behind
        each score. Present the options to the user and wait for an explicit
        selection before acting on them.
    """
    ranked = score_protocols(use_case, requirements)
    if not ranked:
        return tool_error("no_matches", "no protocols matched this use case", use_case=use_case)
    top, *rest = ranked
    payload: dict[str, Any] = {
        "use_case": use_case,
        "requirements": requirements,
        "recommendation": top,
        "runners_up": rest[:2],
        "workflow": (
            "Present the recommendation and runners-up to the user, then wait for an explicit "
            "selection before calling get_security_recommendations (human-in-the-loop confirmation)."
        ),
    }
    if top["score"] == 0:
        payload["confidence"] = "none"
        payload["note"] = (
            "No keyword, intent, or requirement signal matched this use case; the ranking is "
            "catalog order, not evidence. Research with broader capability terms or "
            "include_web=true before acting on it."
        )
    return payload
