"""Prompt registration for the SAC Agent MCP server."""

from fastmcp import FastMCP

from ..prompts.protocol_selection_workflow import protocol_selection_workflow


def register_mcp_prompts(mcp: FastMCP) -> None:
    """Register the human-in-the-loop protocol selection workflow prompt."""
    mcp.prompt(protocol_selection_workflow)
