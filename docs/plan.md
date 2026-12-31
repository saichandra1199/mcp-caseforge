# MCP Caseforge — implementation plan

Historical implementation plan. For current priorities see
[the roadmap](roadmap.md); for the current repository layout see
[development](development.md).

## Context
Developers repeatedly hand-write test inputs for MCP tools, particularly optional
field combinations and invalid inputs. Generate reviewable, deterministic fixtures
from a `tools/list` snapshot without running any tools.

## Project location
Repository root (this historical plan lives in `docs/plan.md`).

## Structure
```
pyproject.toml                    Packaging, CLI entry point, test settings
src/mcp_caseforge/schema.py      Tool snapshot loading and schema validation
src/mcp_caseforge/generator.py   Deterministic schema and description candidates
src/mcp_caseforge/fixtures.py    Fixture format, I/O, offline verification
src/mcp_caseforge/cli.py         generate/check commands
src/mcp_caseforge/__init__.py    Public Python API
tests/                           Unit and CLI integration tests
examples/                        Sample tool snapshot and pytest usage
README.md                        Usage, safety, limitations
```

## Core flow
`tools/list JSON -> validate schemas -> synthesize bounded cases -> validate
each candidate -> review JSON -> pytest or offline check`.

## Responsibilities and stack
Python 3.10+, `jsonschema` for JSON Schema validation, `setuptools` for
packaging, `pytest` for development tests. No MCP connection, model API,
credentials, or network access required.

## Configuration
No configuration files: CLI arguments `--output`, `--max-cases`, `--force`.
Generation never overwrites existing fixture files unless requested.

## Build order
1. Package metadata and schema reader.
2. Generator and fixture format.
3. CLI, example and README.
4. Automated tests and installation smoke test.

## AI integration
None. Prose rules are limited to an explicit before/after-field-name pattern;
generated candidates from prose are labeled `review`, not asserted as true.

## Verification
Run `python -m pytest`, build wheel/sdist with `python -m build`, and run
`mcp-caseforge generate` then `mcp-caseforge check` on the example snapshot.

## Non-goals and stop condition
No live tool execution, automatic semantic correctness oracle, full JSON Schema
instance generation, or AI prompts. Stop when the offline CLI, Python API,
reviewable fixtures and tests work end-to-end.
