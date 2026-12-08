"""x402 payment gating for premium tools.

Implements the x402 "exact" scheme at the tool-call layer: unpaid calls receive
machine-readable payment requirements, paid calls carry a signed X-PAYMENT
header that a facilitator verifies before the tool runs. Payment headers only
exist on the streamable-http transport.
"""

import json
import logging
from decimal import Decimal

import httpx
from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_http_headers
from fastmcp.server.middleware import Middleware, MiddlewareContext

from ..config.settings import settings
from .audit import record_tool_call
from .errors import tool_error
from .governance import current_agent_id

logger = logging.getLogger(__name__)

USDC_DECIMALS = 6


def usdc_to_base_units(amount: str) -> str:
    """Convert a human USDC amount to base units; USDC uses 6 decimals."""
    value = Decimal(amount) * (10**USDC_DECIMALS)
    if value != value.to_integral_value():
        raise ValueError(f"amount '{amount}' has more than {USDC_DECIMALS} decimals")
    return str(int(value))


def build_payment_requirements(tool_name: str) -> dict:
    """Build the x402 payment requirements advertised for one paid tool call."""
    if not settings.x402_pay_to:
        raise ToolError("x402 gating is enabled but X402_PAY_TO is not configured")
    requirements: dict = {
        "scheme": "exact",
        "network": settings.x402_network,
        "maxAmountRequired": usdc_to_base_units(settings.x402_price_per_call),
        "resource": f"mcp://sac-agent/tool/{tool_name}",
        "description": f"SAC Agent: {tool_name}",
        "mimeType": "application/json",
        "payTo": settings.x402_pay_to,
        "maxTimeoutSeconds": 60,
        "asset": settings.x402_asset_address or "USDC",
    }
    if settings.x402_facilitator_url:
        requirements["extra"] = {"facilitator": settings.x402_facilitator_url}
    return requirements


async def verify_payment(payload: str) -> dict:
    """Verify a signed payment payload with the configured x402 facilitator.

    The facilitator's verify endpoint takes the payment payload in the X-PAYMENT
    header and returns success plus the settlement transaction hash.
    """
    if not settings.x402_facilitator_url:
        raise RuntimeError("X402_FACILITATOR_URL is not configured; cannot verify payments")
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            f"{settings.x402_facilitator_url.rstrip('/')}/verify",
            headers={"X-PAYMENT": payload},
        )
        response.raise_for_status()
        return response.json()


def _payment_error(code: str, message: str, **details) -> ToolError:
    return ToolError(json.dumps(tool_error(code, message, **details)))


class PaymentGateMiddleware(Middleware):
    """Require a verified x402 payment before any paid tool runs.

    Settlement is audited as soon as the facilitator verifies the payment, so a
    verified transaction is on record even if the tool call itself fails.
    """

    def __init__(self, paid_tools: set[str]) -> None:
        self.paid_tools = paid_tools

    async def on_call_tool(self, context: MiddlewareContext, call_next):
        tool_name = getattr(context.message, "name", "unknown")
        if tool_name not in self.paid_tools:
            return await call_next(context)
        try:
            payload = get_http_headers().get("x-payment", "").strip()
        except Exception:
            payload = ""
        if not payload:
            raise _payment_error(
                "payment_required",
                "This tool is paid per call via the x402 protocol.",
                payment_requirements=build_payment_requirements(tool_name),
                note=(
                    "Pay the required amount and retry with the X-PAYMENT header (streamable-http deployments only)."
                ),
            )
        if len(payload) > 100_000:
            raise _payment_error("payment_verification_failed", "payment payload exceeds the 100KB header cap")
        try:
            verification = await verify_payment(payload)
        except Exception as exc:
            raise _payment_error("payment_verification_failed", str(exc)) from exc
        if not verification.get("success"):
            raise _payment_error(
                "payment_rejected", verification.get("errorReason", "facilitator rejected the payment")
            )
        await record_tool_call(
            agent_id=current_agent_id(),
            tool_name=tool_name,
            outcome="paid",
            payment_ref=verification.get("transactionHash"),
        )
        return await call_next(context)
