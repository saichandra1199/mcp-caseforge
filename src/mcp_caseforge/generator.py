"""Small, deterministic candidate generator; schema validation is the oracle."""

from __future__ import annotations

import copy
import itertools
import json
import re
from typing import Any, Iterator

from .schema import CaseforgeError, is_valid, normalize_tools

MISSING = object()
AFTER_RULE = re.compile(
    r"\b([A-Za-z_]\w*)\s+must\s+be\s+after\s+([A-Za-z_]\w*)\b",
    re.IGNORECASE,
)
WRONG_VALUES = [None, [], {}, 0, "caseforge-invalid", True]


def _dereference(node: Any, root: dict[str, Any], depth: int) -> Any:
    if not isinstance(node, dict) or "$ref" not in node:
        return node
    if depth >= 6:
        return MISSING
    if len(node) != 1:
        return MISSING
    ref = node["$ref"]
    try:
        target: Any = root
        for segment in ref[2:].split("/"):
            target = target[segment.replace("~1", "/").replace("~0", "~")]
    except (KeyError, IndexError, TypeError):
        return MISSING
    return _dereference(target, root, depth + 1)


def _example(node: Any, root: dict[str, Any], depth: int = 0) -> Any:
    if depth >= 6:
        return MISSING
    node = _dereference(node, root, depth)
    if not isinstance(node, dict):
        return MISSING
    if "$ref" in node:
        return MISSING
    for key in ("const", "enum", "examples", "default"):
        if key in node:
            value = node[key]
            options = value if key in ("enum", "examples") and isinstance(value, list) else [value]
            for option in options:
                if is_valid(option, node):
                    return copy.deepcopy(option)
    for branch in ("anyOf", "oneOf", "allOf"):
        alternatives = node.get(branch)
        if isinstance(alternatives, list):
            for alternative in alternatives:
                value = _example(alternative, root, depth + 1)
                if value is not MISSING and is_valid(value, node):
                    return value
    kind = node.get("type")
    if isinstance(kind, list):
        kind = next((entry for entry in kind if entry != "null"), kind[0] if kind else None)
    if kind == "object" or ("properties" in node and kind is None):
        required = node.get("required", [])
        properties = node.get("properties", {})
        value: dict[str, Any] = {}
        for field in required:
            if not isinstance(field, str) or field not in properties:
                return MISSING
            item = _example(properties[field], root, depth + 1)
            if item is MISSING:
                return MISSING
            value[field] = item
        return value
    if kind == "array":
        item_schema = node.get("items", {})
        count = node.get("minItems", 0)
        if not isinstance(count, int) or count > 3:
            return MISSING
        if count == 0:
            return []
        item = _example(item_schema, root, depth + 1)
        return [copy.deepcopy(item) for _ in range(count)] if item is not MISSING else MISSING
    if kind == "string":
        if node.get("format") == "date":
            return "2026-01-01"
        if node.get("format") == "date-time":
            return "2026-01-01T00:00:00Z"
        if node.get("format") in ("uuid", "email"):
            return (
                "00000000-0000-4000-8000-000000000000"
                if node["format"] == "uuid" else "dev@example.com"
            )
        if "pattern" in node:
            return MISSING
        length = node.get("minLength", 0)
        if not isinstance(length, int) or length > 100:
            return MISSING
        return "x" * length
    if kind in ("number", "integer"):
        floor = node.get("minimum", node.get("exclusiveMinimum", 0))
        if not isinstance(floor, (int, float)) or isinstance(floor, bool):
            return MISSING
        if kind == "number":
            return float(floor) + 1 if "exclusiveMinimum" in node else float(floor)
        return (
            (int(floor) + 1)
            if "exclusiveMinimum" in node
            else (int(floor) + (floor % 1 > 0))
        )
    if kind == "boolean":
        return False
    if kind == "null":
        return None
    if kind is None:
        return "x"
    return MISSING


def _base(schema: dict[str, Any]) -> dict[str, Any] | None:
    value = _example(schema, schema)
    if value is not MISSING and isinstance(value, dict) and is_valid(value, schema):
        return value
    return None


def _description_cases(
    tool: dict[str, Any], base: dict[str, Any]
) -> list[tuple[str, str, dict[str, Any]]]:
    schema = tool["inputSchema"]
    cases: list[tuple[str, str, dict[str, Any]]] = []
    for later, earlier in _date_rules(tool):
        args = copy.deepcopy(base)
        args[later] = "2026-01-01"
        args[earlier] = "2026-01-02"
        if is_valid(args, schema):
            cases.append((
                "review", f"Prose rule candidate: {later} must be after {earlier}", args
            ))
    return cases


def _date_rules(tool: dict[str, Any]) -> list[tuple[str, str]]:
    properties = tool["inputSchema"].get("properties", {})
    if not isinstance(properties, dict):
        return []
    descriptions = [tool.get("description", "")]
    descriptions.extend(
        prop.get("description", "")
        for prop in properties.values()
        if isinstance(prop, dict)
    )
    rules: list[tuple[str, str]] = []
    for description in descriptions:
        if not isinstance(description, str):
            continue
        for match in AFTER_RULE.finditer(description):
            later, earlier = match.groups()
            if later == earlier or later not in properties or earlier not in properties:
                continue
            left, right = properties[later], properties[earlier]
            if not isinstance(left, dict) or not isinstance(right, dict):
                continue
            if left.get("type") != "string" or right.get("type") != "string":
                continue
            if left.get("format") != "date" or right.get("format") != "date":
                continue
            if (later, earlier) not in rules:
                rules.append((later, earlier))
    return rules


def _candidates(
    tool: dict[str, Any], base: dict[str, Any]
) -> Iterator[tuple[str, str, dict[str, Any]]]:
    schema = tool["inputSchema"]
    properties = schema.get("properties", {})
    if not isinstance(properties, dict):
        yield "schema_valid", "required fields", base
        return
    optional = sorted(set(properties) - set(schema.get("required", [])))
    yield "schema_valid", "required fields", base
    yield from _description_cases(tool, base)

    for field in sorted(schema.get("required", [])):
        if field in base:
            args = copy.deepcopy(base)
            del args[field]
            yield "schema_invalid", f"missing required field: {field}", args

    for field in sorted(properties):
        prop = properties[field]
        if not isinstance(prop, dict):
            continue
        for wrong in WRONG_VALUES:
            args = copy.deepcopy(base)
            args[field] = wrong
            if not is_valid(args, schema):
                yield "schema_invalid", f"invalid field: {field}", args
                break

    for field in optional:
        value = _example(properties[field], schema)
        if value is MISSING:
            continue
        args = copy.deepcopy(base)
        args[field] = value
        if is_valid(args, schema):
            yield "schema_valid", f"optional field: {field}", args

    # Pairwise coverage, not a 2**N Cartesian explosion.
    for left, right in itertools.combinations(optional, 2):
        first = _example(properties[left], schema)
        second = _example(properties[right], schema)
        if first is MISSING or second is MISSING:
            continue
        args = copy.deepcopy(base)
        args.update({left: first, right: second})
        if is_valid(args, schema):
            yield "schema_valid", f"optional pair: {left}, {right}", args


def generate_cases(tools: Any, max_cases: int = 32) -> list[dict[str, Any]]:
    """Generate bounded, deduplicated, locally verifiable cases per tool.

    `review` cases are guesses from descriptions, not executable assertions.
    No tools are invoked.
    """
    if isinstance(max_cases, bool) or not isinstance(max_cases, int) or max_cases < 1:
        raise CaseforgeError("max_cases must be a positive integer")
    result: list[dict[str, Any]] = []
    normalized = normalize_tools(tools)
    if not normalized:
        raise CaseforgeError("No tools to generate cases for")
    for tool in sorted(normalized, key=lambda item: item["name"]):
        base = _base(tool["inputSchema"])
        if base is None:
            raise CaseforgeError(
                f"{tool['name']}: could not synthesize a valid base input from its schema"
            )
        for later, earlier in _date_rules(tool):
            if later in base and earlier in base:
                candidate = {**base, earlier: "2026-01-01", later: "2026-01-02"}
                if is_valid(candidate, tool["inputSchema"]):
                    base = candidate
        seen: set[str] = set()
        count = 0
        for expected, reason, args in _candidates(tool, base):
            # The schema is the oracle; a mutation might not invalidate the tool.
            valid = is_valid(args, tool["inputSchema"])
            if (expected == "schema_invalid" and valid) or (
                expected != "schema_invalid" and not valid
            ):
                continue
            key = json.dumps([expected, args], sort_keys=True)
            if key in seen:
                continue
            seen.add(key)
            count += 1
            result.append({
                "id": f"{tool['name']}:{count:03d}",
                "tool": tool["name"],
                "expected": expected,
                "reason": reason,
                "arguments": args,
            })
            if count >= max_cases:
                break
    return result
