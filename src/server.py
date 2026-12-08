"""SAC Agent MCP server entry point.

Creates the FastMCP application and registers all tools, resources, and prompts.
"""

from argparse import ArgumentParser

from fastmcp import FastMCP

from .app.governance import SlidingWindowRateLimiter, ToolCallGovernanceMiddleware
from .app.payments import PaymentGateMiddleware
from .config.settings import settings
from .routers.discovery import register_discovery_routes
from .routers.prompts import register_mcp_prompts
from .routers.resources import register_mcp_resources
from .routers.tools import register_mcp_tools
from .utils.opik_utils import configure_opik


def create_mcp_server() -> FastMCP:
    """Create and configure the SAC Agent MCP server."""
    mcp = FastMCP(name=settings.server_name, version=settings.version)
    mcp.add_middleware(ToolCallGovernanceMiddleware(SlidingWindowRateLimiter(settings.rate_limit_requests_per_minute)))
    if settings.x402_enabled:
        paid_tools = {tool.strip() for tool in settings.x402_paid_tools.split(",") if tool.strip()}
        mcp.add_middleware(PaymentGateMiddleware(paid_tools))
    register_mcp_tools(mcp)
    register_mcp_resources(mcp)
    register_mcp_prompts(mcp)
    register_discovery_routes(mcp)
    return mcp


def main() -> None:
    """Run the server over stdio or streamable HTTP."""
    parser = ArgumentParser(description="SAC Agent MCP server")
    parser.add_argument(
        "--transport",
        "-t",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="Transport protocol for the MCP server.",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind host for HTTP transport (use 0.0.0.0 inside containers).",
    )
    parser.add_argument(
        "--port",
        "-p",
        type=int,
        default=8000,
        help="Port for HTTP transport.",
    )
    args = parser.parse_args()

    if configure_opik():
        print(f"Opik monitoring enabled for project: {settings.opik_project_name}")
    else:
        print("Opik monitoring disabled (missing configuration)")

    mcp = create_mcp_server()
    if args.transport == "streamable-http":
        mcp.run(transport=args.transport, host=args.host, port=args.port)
    else:
        mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
