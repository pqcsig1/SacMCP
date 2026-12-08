"""Discovery routes: standards-based files that teach agents what this server is.

Serves /llms.txt (llmstxt.org) and /.well-known/agent-card.json (A2A 1.0,
IANA-registered well-known URI). Deliberately does not serve invented well-known
files such as /.well-known/mcp.json: no active specification defines them, and
emitting them is a documented anti-pattern.
"""

import json
from functools import lru_cache
from pathlib import Path

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse

REPO_ROOT = Path(__file__).resolve().parents[2]
LLMS_TXT = REPO_ROOT / "llms.txt"
AGENT_CARD = REPO_ROOT / ".well-known" / "agent-card.json"


@lru_cache(maxsize=2)
def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def register_discovery_routes(mcp: FastMCP) -> None:
    """Register the discovery routes on the server's HTTP app."""

    @mcp.custom_route("/llms.txt", methods=["GET"])
    async def llms_txt(request: Request) -> PlainTextResponse:
        return PlainTextResponse(_read(LLMS_TXT), media_type="text/plain; charset=utf-8")

    @mcp.custom_route("/.well-known/agent-card.json", methods=["GET"])
    async def agent_card(request: Request) -> JSONResponse:
        return JSONResponse(json.loads(_read(AGENT_CARD)))
