import copy

import pytest

from mcp_caseforge import CaseforgeError, check_cases, generate_cases, load_tools


def sample_tool():
    return {
        "name": "lookup",
        "inputSchema": {
            "type": "object",
            "properties": {
                "key": {"type": "string", "minLength": 1},
                "one": {"type": "integer", "minimum": 1},
                "two": {"type": "string", "enum": ["a", "b"]},
            },
            "required": ["key"],
            "additionalProperties": False,
        },
    }


def test_generates_missing_invalid_optional_and_pair():
    cases = generate_cases([sample_tool()])
    reasons = {case["reason"]: case for case in cases}
    assert "missing required field: key" in reasons
    assert "invalid field: two" in reasons
    assert "optional field: one" in reasons
    assert "optional pair: one, two" in reasons
    assert reasons["optional pair: one, two"]["arguments"] == {
        "key": "x", "one": 1, "two": "a"
    }
    assert check_cases([sample_tool()], {"format_version": 1, "cases": cases}) == len(cases)
    assert generate_cases([sample_tool()]) == cases
    assert len(generate_cases([sample_tool()], max_cases=2)) == 2


def test_review_case_is_schema_valid_but_semantically_invalid():
    tools = load_tools("examples/tools.json")
    cases = generate_cases(tools)
    review, = (case for case in cases if case["expected"] == "review")
    assert review["arguments"]["end_date"] < review["arguments"]["start_date"]
    base = cases[0]["arguments"]
    assert base["end_date"] > base["start_date"]
    assert check_cases(tools, {"format_version": 1, "cases": cases}) == len(cases)


def test_all_optional_object():
    tool = {
        "name": "list",
        "inputSchema": {
            "type": "object",
            "properties": {"limit": {"type": "integer", "minimum": 0}},
        },
    }
    cases = generate_cases([tool])
    assert cases[0]["arguments"] == {}
    assert any(case["arguments"] == {"limit": 0} for case in cases)


def test_local_refs_and_oneof():
    tool = {
        "name": "fetch",
        "inputSchema": {
            "type": "object",
            "$defs": {"id": {"type": "string", "minLength": 2}},
            "properties": {"id": {"$ref": "#/$defs/id"}},
            "required": ["id"],
        },
    }
    assert generate_cases([tool])[0]["arguments"] == {"id": "xx"}
    tool["inputSchema"]["properties"]["id"] = {
        "oneOf": [{"type": "integer", "const": 1}, {"type": "string", "const": "x"}]
    }
    assert generate_cases([tool])[0]["arguments"] == {"id": 1}


def test_nested_schema_and_local_ref():
    tool = {
        "name": "nested",
        "inputSchema": {
            "type": "object",
            "$defs": {"nonempty": {"type": "string", "minLength": 2}},
            "properties": {
                "filter": {
                    "type": "object",
                    "properties": {"term": {"$ref": "#/$defs/nonempty"}},
                    "required": ["term"],
                    "additionalProperties": False,
                },
                "items": {
                    "type": "array",
                    "minItems": 1,
                    "maxItems": 2,
                    "items": {"type": "integer", "minimum": 1},
                },
            },
            "required": ["filter", "items"],
        },
    }
    case, = (case for case in generate_cases([tool]) if case["reason"] == "required fields")
    assert case["arguments"] == {"filter": {"term": "xx"}, "items": [1]}


def test_invalid_default_is_ignored_in_favor_of_valid_generated_value():
    tool = sample_tool()
    tool["inputSchema"]["properties"]["key"]["default"] = ""
    assert generate_cases([tool])[0]["arguments"]["key"] == "x"


def test_uuid_format_gets_valid_example():
    tool = sample_tool()
    tool["inputSchema"]["properties"]["key"] = {"type": "string", "format": "uuid"}
    assert generate_cases([tool])[0]["arguments"]["key"] == (
        "00000000-0000-4000-8000-000000000000"
    )


def test_unknown_type_is_not_guessed():
    tool = sample_tool()
    tool["inputSchema"]["properties"]["key"]["type"] = "custom"
    with pytest.raises(CaseforgeError, match="invalid inputSchema"):
        generate_cases([tool])


def test_uncertain_schema_fails_clearly_instead_of_making_fake_case():
    tool = sample_tool()
    tool["inputSchema"]["properties"]["key"]["pattern"] = "^[A-Z]+$"
    with pytest.raises(CaseforgeError, match="could not synthesize"):
        generate_cases([tool])


@pytest.mark.parametrize("max_cases", [0, -1, True, "2"])
def test_rejects_bad_limit(max_cases):
    with pytest.raises(CaseforgeError, match="positive integer"):
        generate_cases([sample_tool()], max_cases=max_cases)


def test_schema_drift_is_detected():
    tools = [sample_tool()]
    fixture = {"format_version": 1, "cases": generate_cases(tools)}
    changed = copy.deepcopy(tools)
    changed[0]["inputSchema"]["properties"]["key"]["minLength"] = 2
    with pytest.raises(CaseforgeError, match="valid|invalid"):
        check_cases(changed, fixture)


def test_bad_case_is_rejected():
    tools = [sample_tool()]
    fixture = {"format_version": 1, "cases": generate_cases(tools)}
    fixture["cases"][0]["expected"] = "schema_invalid"
    with pytest.raises(CaseforgeError, match="expected schema_invalid"):
        check_cases(tools, fixture)
