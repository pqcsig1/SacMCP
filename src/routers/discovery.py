"""Discovery routes: standards-based files that teach agents what this server is.

Serves /llms.txt (llmstxt.org), /.well-known/agent-card.json (A2A 1.0,
IANA-registered well-known URI), the MCP Server Card at /mcp/server-card
(SEP-2127's reserved <streamable-http-url>/server-card location), and the AI
Catalog at /.well-known/ai-catalog.json that points clients at the card. Does
not serve /.well-known/mcp.json: no specification defines that path, and
SEP-2127 considered and rejected hosting the card under .well-known.
"""

import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, Response

REPO_ROOT = Path(__file__).resolve().parents[2]
LLMS_TXT = REPO_ROOT / "llms.txt"
AGENT_CARD = REPO_ROOT / ".well-known" / "agent-card.json"
AI_CATALOG = REPO_ROOT / ".well-known" / "ai-catalog.json"
SERVER_CARD = REPO_ROOT / "server-card.json"

# SEP-2127 discovery.md: the card and catalog are public read-only metadata, so
# wide CORS is safe; Cache-Control plus ETag lets clients revalidate instead of
# refetching an unchanged document.
_CACHEABLE_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET",
    "Access-Control-Allow-Headers": "Content-Type, If-None-Match",
    "Access-Control-Expose-Headers": "ETag",
    "Cache-Control": "public, max-age=3600",
}


@lru_cache(maxsize=4)
def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _etag(body: str) -> str:
    return f'"{sha256(body.encode("utf-8")).hexdigest()}"'


def _matches_if_none_match(request: Request, etag: str) -> bool:
    if_none_match = request.headers.get("if-none-match")
    if not if_none_match:
        return False
    candidates = {tag.strip().removeprefix("W/") for tag in if_none_match.split(",")}
    return "*" in candidates or etag in candidates


def _cacheable_json(request: Request, body: str, media_type: str) -> Response:
    etag = _etag(body)
    if _matches_if_none_match(request, etag):
        return Response(status_code=304, headers={**_CACHEABLE_HEADERS, "ETag": etag})
    return Response(content=body, media_type=media_type, headers={**_CACHEABLE_HEADERS, "ETag": etag})


def register_discovery_routes(mcp: FastMCP) -> None:
    """Register the discovery routes on the server's HTTP app."""

    @mcp.custom_route("/llms.txt", methods=["GET"])
    async def llms_txt(request: Request) -> PlainTextResponse:
        return PlainTextResponse(_read(LLMS_TXT), media_type="text/plain; charset=utf-8")

    @mcp.custom_route("/.well-known/agent-card.json", methods=["GET"])
    async def agent_card(request: Request) -> JSONResponse:
        return JSONResponse(json.loads(_read(AGENT_CARD)))

    @mcp.custom_route("/mcp/server-card", methods=["GET"])
    async def server_card(request: Request) -> Response:
        return _cacheable_json(request, _read(SERVER_CARD), "application/mcp-server-card+json")

    @mcp.custom_route("/.well-known/ai-catalog.json", methods=["GET"])
    async def ai_catalog(request: Request) -> Response:
        return _cacheable_json(request, _read(AI_CATALOG), "application/ai-catalog+json")
