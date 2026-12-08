"""Resource registration for the SAC Agent MCP server."""

from fastmcp import FastMCP

from ..resources.catalog_resources import mcp_hardening_guide, protocol_catalog


def register_mcp_resources(mcp: FastMCP) -> None:
    """Register protocol catalog and hardening guide resources."""
    mcp.resource("protocol://catalog")(protocol_catalog)
    mcp.resource("guide://mcp-hardening")(mcp_hardening_guide)
