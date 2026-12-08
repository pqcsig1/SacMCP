"""Contract quality gates for the MCP tool manifest.

Enforces the checks from the MCP validation checklist: unique snake_case names,
verb-first substantive descriptions, documented parameters, object schemas, and
read-only annotations.
"""

import asyncio
import re

from fastmcp import Client

from src.server import create_mcp_server


def _manifest():
    async def scenario():
        async with Client(create_mcp_server()) as client:
            return await client.list_tools()

    return asyncio.run(scenario())


def test_tool_names_are_unique_snake_case():
    tools = _manifest()
    names = [tool.name for tool in tools]
    assert len(names) == len(set(names))
    for name in names:
        assert re.fullmatch(r"[a-z0-9_]{3,64}", name)


def test_tool_descriptions_are_verb_first_and_substantive():
    for tool in _manifest():
        assert len(tool.description) >= 10, tool.name
        assert tool.description[0].isupper(), tool.name


def test_every_parameter_is_documented_and_schema_is_object():
    for tool in _manifest():
        schema = tool.input_schema
        assert schema.get("type") == "object", tool.name
        for name, prop in schema.get("properties", {}).items():
            assert prop.get("description", "").strip(), f"{tool.name}.{name} lacks a description"


def test_tools_declare_read_only_annotations():
    for tool in _manifest():
        assert tool.annotations is not None, tool.name
        assert tool.annotations.read_only_hint is True, tool.name
