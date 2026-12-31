"""Offline example. Generate examples/cases.json first (see README)."""

from pathlib import Path

from mcp_caseforge import check_cases, load_fixture, load_tools


def test_generated_cases_match_tool_schemas():
    folder = Path(__file__).parent
    tools = load_tools(folder / "tools.json")
    fixture = load_fixture(folder / "cases.json")
    assert check_cases(tools, fixture) > 0
