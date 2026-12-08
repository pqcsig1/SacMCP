"""Tool registration for the SAC Agent MCP server."""

from fastmcp import FastMCP
from mcp.types import ToolAnnotations

from ..tools.get_security_recommendations import get_security_recommendations
from ..tools.research_protocols import research_protocols
from ..tools.select_protocol import select_protocol
from ..tools.transcribe_youtube import transcribe_youtube


def register_mcp_tools(mcp: FastMCP) -> None:
    """Register research, transcription, selection, and recommendation tools.

    All tools are read-only (they never modify their environment; auditing and
    payment gating happen in middleware), so each declares readOnlyHint.
    openWorldHint marks the two tools that reach the open web or video.
    """
    mcp.tool(research_protocols, annotations=ToolAnnotations(read_only_hint=True, open_world_hint=True))
    mcp.tool(transcribe_youtube, annotations=ToolAnnotations(read_only_hint=True, open_world_hint=True))
    mcp.tool(select_protocol, annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False))
    mcp.tool(get_security_recommendations, annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False))
