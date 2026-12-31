"""Read MCP tool listings and validate their input schemas."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError


class CaseforgeError(ValueError):
    """An invalid tool listing, fixture or unrepresentable schema."""


def load_tools(path: str | Path) -> list[dict[str, Any]]:
    """Read a saved `tools/list` result; nothing is connected or executed."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CaseforgeError(f"Could not read tools JSON from {path}: {exc}") from exc
    return normalize_tools(data)


def normalize_tools(data: Any) -> list[dict[str, Any]]:
    """Accept a `tools/list` result or an array of tool definitions."""
    if isinstance(data, dict):
        data = data.get("tools")
    if not isinstance(data, list):
        raise CaseforgeError("Expected a JSON array of tools or an object with a 'tools' array")

    tools: list[dict[str, Any]] = []
    names: set[str] = set()
    for index, tool in enumerate(data):
        if not isinstance(tool, dict):
            raise CaseforgeError(f"Tool #{index + 1} must be an object")
        name = tool.get("name")
        if not isinstance(name, str) or not name:
            raise CaseforgeError(f"Tool #{index + 1} needs a nonempty string 'name'")
        if name in names:
            raise CaseforgeError(f"Duplicate tool name: {name}")
        schema = tool.get("inputSchema")
        if not isinstance(schema, dict) or schema.get("type") != "object":
            raise CaseforgeError(f"{name}: 'inputSchema' must be an object schema")
        reject_remote_refs(schema, name)
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            raise CaseforgeError(f"{name}: invalid inputSchema: {exc.message}") from exc
        required = schema.get("required", [])
        props = schema.get("properties", {})
        if not isinstance(props, dict) or not all(field in props for field in required):
            raise CaseforgeError(
                f"{name}: required fields must be listed in object properties"
            )
        names.add(name)
        tools.append(tool)
    return tools


def reject_remote_refs(node: Any, name: str) -> None:
    """Avoid fetching remote data while processing untrusted schema snapshots."""
    if isinstance(node, dict):
        if "$id" in node or "$dynamicRef" in node or "$recursiveRef" in node:
            raise CaseforgeError(f"{name}: $id and dynamic/recursive refs are not supported")
        dialect = node.get("$schema")
        if dialect is not None and dialect != "https://json-schema.org/draft/2020-12/schema":
            raise CaseforgeError(f"{name}: only JSON Schema draft 2020-12 is supported")
        ref = node.get("$ref")
        if isinstance(ref, str) and not ref.startswith("#/"):
            raise CaseforgeError(f"{name}: only local JSON Pointer $ref values are supported")
        if isinstance(ref, str) and len(node) != 1:
            raise CaseforgeError(f"{name}: $ref with sibling keywords is unsupported")
        if "$anchor" in node or "$dynamicAnchor" in node or "$vocabulary" in node:
            raise CaseforgeError(f"{name}: schema anchors and custom vocabularies are unsupported")
        for value in node.values():
            reject_remote_refs(value, name)
    elif isinstance(node, list):
        for value in node:
            reject_remote_refs(value, name)


def is_valid(arguments: Any, schema: Mapping[str, Any]) -> bool:
    return Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(arguments)
