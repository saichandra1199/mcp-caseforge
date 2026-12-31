"""Command-line entry point."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import Sequence

from .fixtures import check_cases, load_fixture, save_fixture
from .generator import generate_cases
from .schema import CaseforgeError, load_tools


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mcp-caseforge",
        description="Generate and check reviewable MCP tool input fixtures offline.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    generate = commands.add_parser("generate", help="Generate candidate fixtures")
    generate.add_argument("tools", help="Saved tools/list response (JSON)")
    generate.add_argument("--output", required=True, help="Output fixture JSON file")
    generate.add_argument("--max-cases", type=int, default=32, help="Max cases per tool")
    generate.add_argument("--force", action="store_true", help="Overwrite existing fixture")
    check = commands.add_parser("check", help="Verify fixtures against current schemas")
    check.add_argument("tools", help="Saved tools/list response (JSON)")
    check.add_argument("fixture", help="Fixture JSON file")
    args = parser.parse_args(argv)

    try:
        tools = load_tools(args.tools)
        if args.command == "generate":
            cases = generate_cases(tools, max_cases=args.max_cases)
            save_fixture(args.output, cases, force=args.force)
            summary = Counter(case["expected"] for case in cases)
            print(
                f"Wrote {len(cases)} cases to {args.output} "
                f"({summary['schema_valid']} valid, {summary['schema_invalid']} invalid, "
                f"{summary['review']} review)"
            )
            print("No tools were called. Review fixtures before using them in live tests.")
        else:
            count = check_cases(tools, load_fixture(args.fixture))
            print(f"Checked {count} cases against current schemas; no tools were called.")
    except CaseforgeError as exc:
        parser.exit(2, f"mcp-caseforge: {exc}\n")
    return 0
