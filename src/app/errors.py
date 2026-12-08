"""Consistent structured errors for MCP tool responses.

Every tool failure returns the same shape so agents can branch on the code:

    {"error": {"code": "...", "message": "...", "details": {...}}}
"""


def tool_error(code: str, message: str, **details) -> dict:
    """Build the structured error payload shared by all tools."""
    return {"error": {"code": code, "message": message, "details": details}}
