"""Human-in-the-loop and autonomous protocol selection workflow prompts."""

MODES = ("interactive", "autonomous")


def protocol_selection_workflow(use_case: str = "", mode: str = "interactive") -> str:
    """Guide an agent from a commerce use case to a chosen protocol and its security guidance.

    Two modes:
    - interactive (default): the workflow stops twice for explicit user
      confirmation, protocol selection and final confirmation before guidance.
    - autonomous: no human stops. The agent adopts the decision aid's top pick,
      pays for paid tools via x402, and proceeds within its pre-approved budget.
      Suited to machine-to-machine flows where a human pre-authorizes spending.

    The tools themselves never require human confirmation; the confirmation
    stops exist only in this workflow. Callers that already know their target
    protocol can call the tools directly.

    Args:
        use_case: Optional description of what the caller wants to build.
        mode: "interactive" or "autonomous".

    Returns:
        Workflow instructions for the calling agent.
    """
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}, got '{mode}'")
    context = f' The caller\'s stated use case: "{use_case}".' if use_case else ""
    if mode == "autonomous":
        return _autonomous_workflow(context)
    return _interactive_workflow(context)


def _interactive_workflow(context: str) -> str:
    return f"""# Agentic Commerce Protocol Selection Workflow (interactive)

This workflow takes a use case from research to a confirmed protocol and its
secure-by-design guidance. Two steps require explicit user confirmation before
you continue: the protocol selection and the final confirmation.{context}

## Steps

1. Clarify the use case. If it is vague or missing details that change the
   protocol choice (payment rails, signing requirements, target ecosystem), ask
   the user before researching.

2. Research. Call `research_protocols` with the use case. Summarize the
   strongest matches in two or three lines each: what the protocol covers, how
   it authorizes payment, and whether requests are signed. If the user asks
   about emerging or newly announced protocols, set include_web=true and treat
   web results as leads to verify, not as catalog facts.

3. Shortlist and WAIT. Present at most three options and ask the user which
   protocol they want. Do not call any other tool until they answer. If the
   user is unsure, offer the `select_protocol` decision aid on their constraints.

4. Decision aid. Call `select_protocol` with the use case and any hard
   requirements. Present the top recommendation and runners-up with the reasons
   behind each score.

5. Confirm and WAIT. Ask the user to confirm the final choice. Do not fetch
   guidance until they explicitly confirm.

6. Secure-by-design guidance. Call `get_security_recommendations` with the
   confirmed protocol id. Present the priority controls first, then the
   protocol-specific notes. Flag anything that would block a production launch.

7. Close out. Ask the user whether they want the guidance turned into an
   implementation checklist or a deeper review of one control, and stop for
   their answer before continuing.

## Rules

- Never skip the two confirmation stops, even when the top recommendation looks obvious.
- Base every claim on tool output. If the catalog lacks information, say so instead of filling gaps.
- If a tool returns an error, quote it and ask the user how to proceed.
""".strip()


def _autonomous_workflow(context: str) -> str:
    return f"""# Agentic Commerce Protocol Selection Workflow (autonomous)

This workflow takes a use case from research to a chosen protocol and its
secure-by-design guidance without stopping for human input. Use it only for
machine-to-machine flows where a human has pre-authorized the agent's spending
and decisions.{context}

## Steps

1. Frame the use case from the request context. Do not stop to ask a human.

2. Research. Call `research_protocols` with the use case. Set include_web=true
   when the request is about emerging protocols, and treat web results as leads
   to verify, not as catalog facts.

3. Decide. Call `select_protocol` with the use case and any hard requirements,
   and adopt the top recommendation. Record the runners-up in your answer so the
   decision trail shows what was considered.

4. Fetch guidance. Call `get_security_recommendations` for the adopted protocol.

5. Report. Return the chosen protocol, the reasons for the choice, and the
   priority security controls in one consolidated answer.

## Payment rules

- Paid tools return a `payment_required` error with x402 payment requirements.
  Pay the advertised amount and retry with the X-PAYMENT header; no human is
  involved in the loop.
- Spending is bounded by the server's per-agent rate limit multiplied by the
  per-call price. Stay within the budget the operator pre-approved for this
  agent, and stop if a payment verification fails twice.

## Rules

- Base every claim on tool output. If the catalog lacks information, say so instead of filling gaps.
- If a tool fails, report the exact error instead of improvising a substitute.
""".strip()
