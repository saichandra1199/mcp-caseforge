"""Offline fixture serialization and schema-only verification."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .schema import CaseforgeError, is_valid, normalize_tools

FORMAT_VERSION = 1
EXPECTATIONS = {"schema_valid", "schema_invalid", "review"}


def save_fixture(
    path: str | Path, cases: list[dict[str, Any]], *, force: bool = False
) -> None:
    """Write JSON without overwriting a developer's edits unless requested."""
    destination = Path(path)
    try:
        with destination.open("w" if force else "x", encoding="utf-8") as output:
            json.dump({"format_version": FORMAT_VERSION, "cases": cases}, output, indent=2)
            output.write("\n")
    except FileExistsError as exc:
        raise CaseforgeError(f"{destination} exists; use --force to overwrite") from exc
    except (OSError, TypeError, ValueError) as exc:
        raise CaseforgeError(f"Could not write fixture to {destination}: {exc}") from exc


def load_fixture(path: str | Path) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CaseforgeError(f"Could not read fixture from {path}: {exc}") from exc
    if not isinstance(data, dict) or data.get("format_version") != FORMAT_VERSION:
        raise CaseforgeError(f"Expected fixture format_version {FORMAT_VERSION}")
    if not isinstance(data.get("cases"), list):
        raise CaseforgeError("Fixture needs a 'cases' array")
    return data


def check_cases(tools: Any, fixture: dict[str, Any]) -> int:
    """Check case classifications against the current schemas without tool calls.

    `review` checks *schema* validity only. Prose semantics require human review.
    """
    if not isinstance(fixture, dict) or fixture.get("format_version") != FORMAT_VERSION:
        raise CaseforgeError(f"Expected fixture format_version {FORMAT_VERSION}")
    cases = fixture.get("cases")
    if not isinstance(cases, list):
        raise CaseforgeError("Fixture needs a 'cases' array")
    schemas = {
        tool["name"]: tool["inputSchema"] for tool in normalize_tools(tools)
    }
    ids: set[str] = set()
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            raise CaseforgeError(f"Case #{index + 1} must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id or case_id in ids:
            raise CaseforgeError(f"Case #{index + 1} needs a unique, nonempty string id")
        ids.add(case_id)
        name = case.get("tool")
        if not isinstance(name, str) or name not in schemas:
            raise CaseforgeError(f"{case_id}: unknown tool {name!r}")
        expected = case.get("expected")
        if not isinstance(expected, str) or expected not in EXPECTATIONS:
            raise CaseforgeError(f"{case_id}: unknown expectation {expected!r}")
        args = case.get("arguments")
        if not isinstance(args, dict):
            raise CaseforgeError(f"{case_id}: arguments must be a JSON object")
        valid = is_valid(args, schemas[name])
        if valid != (expected != "schema_invalid"):
            raise CaseforgeError(
                f"{case_id}: expected {expected}, but arguments are "
                f"{'valid' if valid else 'invalid'} under the current schema"
            )
    return len(cases)
