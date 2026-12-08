"""Interactive plain-Python client for the SAC Agent MCP server.

Runs the human-in-the-loop protocol selection workflow over the in-memory
transport: research, user selection, decision aid, confirmation, and
secure-by-design guidance. No LLM orchestrates this client; the human does.

Usage (from the repository root):
    uv run python -m client.demo
    uv run python -m client.demo --use-case "monetize an MCP endpoint" --auto
"""

import argparse
import asyncio

from fastmcp import Client

from src.server import create_mcp_server


def print_section(title: str) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def show_matches(result) -> None:
    matches = result.data["matches"]
    if not matches:
        print("No catalog matches for this query; the decision aid can still rank protocols by intent.")
        return
    for match in matches[:3]:
        protocol = match["protocol"]
        print(f"- {protocol['abbreviation']} ({protocol['name']}), score {match['score']}")
        print(f"  {protocol['summary'][:100]}...")
        if match["reasons"]:
            print(f"  why: {', '.join(match['reasons'])}")


async def run(use_case: str, auto: bool) -> None:
    """Execute the selection workflow against the server."""
    async with Client(create_mcp_server()) as client:
        tools = await client.list_tools()
        print(f"Connected. {len(tools)} tools: {', '.join(t.name for t in tools)}")

        overview = await client.call_tool("research_protocols", {"query": ""})
        valid_ids = [match["protocol"]["id"] for match in overview.data["matches"]]

        print_section(f"Research: {use_case}")
        show_matches(await client.call_tool("research_protocols", {"query": use_case}))

        chosen = None
        if not auto:
            while True:
                answer = input(
                    f"\nSelect a protocol id ({', '.join(valid_ids)}), or press Enter for the decision aid: "
                ).strip()
                if not answer or answer in valid_ids:
                    chosen = answer or None
                    break
                print(f"Unknown protocol '{answer}'. Choose one of: {', '.join(valid_ids)}")

        if not chosen:
            print_section("Five-second decision aid")
            selection = await client.call_tool("select_protocol", {"use_case": use_case})
            recommendation = selection.data["recommendation"]
            print(f"Top pick: {recommendation['protocol']['abbreviation']} (score {recommendation['score']})")
            if recommendation["reasons"]:
                print(f"Reasons: {', '.join(recommendation['reasons'])}")
            if recommendation["score"] == 0:
                print("Warning: no evidence-based match (top score 0); this ranking is catalog order, not signal.")
            runners_up = ", ".join(r["protocol"]["abbreviation"] for r in selection.data["runners_up"])
            print(f"Runners-up: {runners_up or 'none'}")
            chosen = recommendation["protocol"]["id"]

        if auto:
            print(f"\nAuto mode: confirming '{chosen}' without a prompt.")
        elif input(f"\nConfirm '{chosen}' before fetching guidance? [y/N] ").strip().lower() != "y":
            print("Selection not confirmed. Stopping, per the human-in-the-loop workflow.")
            return

        print_section(f"Secure-by-design guidance: {chosen}")
        guidance = await client.call_tool("get_security_recommendations", {"protocol_id": chosen})
        data = guidance.data
        if "error" in data:
            error = data["error"]
            print(f"Guidance unavailable [{error['code']}]: {error['message']}")
            return
        print(f"Priority controls: {', '.join(data['priority_controls'])}")
        for note in data["protocol_notes"]:
            print(f"- {note}")


def main() -> None:
    parser = argparse.ArgumentParser(description="SAC Agent MCP client demo")
    parser.add_argument("--use-case", default="", help="Use case to run; prompts for one when omitted.")
    parser.add_argument("--auto", action="store_true", help="Skip confirmation prompts (demo or CI mode).")
    args = parser.parse_args()
    use_case = args.use_case or input("Describe your agentic commerce use case: ").strip()
    if not use_case:
        raise SystemExit("A use case is required.")
    asyncio.run(run(use_case, args.auto))


if __name__ == "__main__":
    main()
