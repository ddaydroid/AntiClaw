"""Tests for ToolRegistry and GetCurrentTimeTool."""

import pytest

from anticlaw.tools.get_current_time import GetCurrentTimeTool
from anticlaw.tools.registry import ToolRegistry, build_default_registry


def test_tool_registers_and_retrieves():
    registry = ToolRegistry()
    tool = GetCurrentTimeTool()
    registry.register(tool)
    assert registry.get("get_current_time") is tool


def test_duplicate_registration_raises():
    registry = ToolRegistry()
    registry.register(GetCurrentTimeTool())
    with pytest.raises(ValueError, match="already registered"):
        registry.register(GetCurrentTimeTool())


def test_to_openai_schema_shape():
    tool = GetCurrentTimeTool()
    schema = tool.to_openai_schema()
    assert schema["type"] == "function"
    assert schema["function"]["name"] == "get_current_time"
    assert "description" in schema["function"]
    assert "parameters" in schema["function"]


def test_all_schemas_returns_list():
    registry = build_default_registry()
    schemas = registry.all_schemas()
    assert len(schemas) == 1
    assert schemas[0]["function"]["name"] == "get_current_time"


def test_all_schemas_with_allowed_filter():
    registry = build_default_registry()
    assert len(registry.all_schemas(allowed=["get_current_time"])) == 1
    assert len(registry.all_schemas(allowed=[])) == 0
    assert len(registry.all_schemas(allowed=["nonexistent"])) == 0


@pytest.mark.asyncio
async def test_execute_returns_iso_string():
    tool = GetCurrentTimeTool()
    result = await tool.execute()
    # Basic ISO 8601 sanity: contains T separator and timezone offset
    assert "T" in result
    # Should parse without error
    from datetime import datetime
    datetime.fromisoformat(result)
