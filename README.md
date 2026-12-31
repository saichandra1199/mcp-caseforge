# MCP Caseforge

**Generate reviewable test inputs for MCP tools instead of writing every case by hand.**

MCP Caseforge is an installable Python package and command-line tool. It reads a
saved MCP `tools/list` response and writes JSON fixtures containing examples of
schema-valid inputs, schema-invalid inputs, and selected optional-field
combinations. When it recognizes a very specific date rule in a tool
description, it also suggests a case for **human review**.

It runs **offline**. It does not connect to an MCP server, execute tools, call
an AI model, or decide whether a tool's business logic is correct.

## The problem it solves

When building an MCP server, a developer typically repeats the following work
for each tool:

1. Identify required and optional parameters in its `inputSchema`.
2. Write at least one valid request.
3. Invent inputs with missing required fields or wrong types.
4. Exercise useful combinations of optional fields.
5. Update the cases when a schema changes.

Caseforge automates *candidate generation* and *offline schema checking*.
Developers retain control of the fixtures and any tests that actually invoke
tools.

## Quick start

From the root of this repository:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install .

mcp-caseforge generate examples/tools.json --output examples/my-cases.json
mcp-caseforge check examples/tools.json examples/my-cases.json
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.
The package requires **Python 3.10 or later**. You can use
`python -m mcp_caseforge` in place of `mcp-caseforge`.

The sample produces output like:

```text
Wrote 10 cases to examples/my-cases.json (2 valid, 7 invalid, 1 review)
No tools were called. Review fixtures before using them in live tests.
Checked 10 cases against current schemas; no tools were called.
```

The repository also includes a committed sample fixture at
`examples/cases.json`. To run its example pytest test:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q examples/test_tool_schemas.py
```

## Provide a tool listing

Export a `tools/list` result from **your own** MCP server to a JSON file.
Caseforge does not fetch it for you. The file can contain either the result
object with a `tools` array, or just the array of tool definitions.

For example, save this as `tools.json`:

```json
{
  "tools": [
    {
      "name": "find_orders",
      "description": "Find orders. end_date must be after start_date.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "customer_id": {"type": "string", "minLength": 1},
          "start_date": {"type": "string", "format": "date"},
          "end_date": {"type": "string", "format": "date"},
          "status": {"type": "string", "enum": ["open", "closed"]}
        },
        "required": ["customer_id", "start_date", "end_date"],
        "additionalProperties": false
      }
    }
  ]
}
```

Each tool must have a unique, nonempty `name` and an object-valued
`inputSchema`. The reader validates the schema before generating any cases.
Never put secrets or production customer data into a snapshot or fixture that
you intend to commit.

## Generate cases

Choose an output path whose parent directory already exists:

```bash
mcp-caseforge generate tools.json --output cases.json
```

Options:

| Option | Meaning |
| --- | --- |
| `--output PATH` | Required destination for the generated JSON fixture. |
| `--max-cases N` | Maximum cases **per tool**; defaults to `32`. |
| `--force` | Replace an existing output file. Without it, Caseforge refuses to overwrite the file. |

Generation is deterministic: the same tool listing and options produce the
same cases and IDs. Cases are capped per tool; a small `--max-cases` value can
exclude later optional-field combinations. The generator checks each candidate
against the declared schema before including it.

**Review the resulting file.** Examples such as `"x"` or a sample date satisfy
the schema, but may not be meaningful for the real service. Keep useful cases,
edit placeholders, and add hand-written cases for rules that the schema cannot
express. Committing reviewed fixtures lets you see changes in code review.

### What the fixture contains

A fixture has `format_version: 1` and an array of cases:

```json
{
  "format_version": 1,
  "cases": [
    {
      "id": "find_orders:001",
      "tool": "find_orders",
      "expected": "schema_valid",
      "reason": "required fields",
      "arguments": {
        "customer_id": "x",
        "start_date": "2026-01-01",
        "end_date": "2026-01-02"
      }
    }
  ]
}
```

| `expected` | What it means | What it **does not** mean |
| --- | --- | --- |
| `schema_valid` | Arguments satisfy `inputSchema`. | The tool will succeed or return the desired result. |
| `schema_invalid` | Arguments fail `inputSchema`. | The tool will reject them in any particular way. |
| `review` | Arguments satisfy `inputSchema`; a recognized prose rule suggests a possible semantic edge case. | The prose was understood perfectly, or the server will reject the call. |

The `reason` explains why a case was generated; `id` identifies the case in
tests and reports. Case IDs are generated from the tool name and sequence
number; they are **not guaranteed to stay the same** if the listing changes.

### What it generates today

- A schema-valid baseline containing required fields.
- Missing-required-field candidates.
- One schema-invalid mutation for each field where a simple mutation works.
- A schema-valid candidate for each optional field where an example can be made.
- Schema-valid candidates with pairs of optional fields. These cover field
  presence, not every combination of possible *values*.
- A `review` candidate for a narrowly recognized description-based date rule.

All are suggestions for test inputs, not generated live integration tests.

## Check reviewed fixtures

After changing your tool definitions or editing a fixture:

```bash
mcp-caseforge check tools.json cases.json
```

`check` verifies the fixture version and structure, unique case IDs, known
tool names, and whether each case still has its declared **schema**
classification. It returns exit status `0` when these checks pass and `2` on
invalid input or a mismatch, making it suitable for a CI step.

If you change a field from `string` to `integer`, for example, a previously
valid case containing a string will fail this check. Conversely, an invalid
case can become schema-valid after a schema change and will also fail the
check. A passing check says *nothing* about actual tool behavior or whether
`review` cases violate business rules.

## Use fixtures from Python or pytest

The public API exposes `load_tools`, `generate_cases`, `save_fixture`,
`load_fixture`, and `check_cases`:

```python
from mcp_caseforge import (
    check_cases,
    generate_cases,
    load_fixture,
    load_tools,
    save_fixture,
)

tools = load_tools("tools.json")
cases = generate_cases(tools, max_cases=20)
save_fixture("cases.json", cases)  # Raises if the file already exists.

fixture = load_fixture("cases.json")
assert check_cases(tools, fixture) == len(fixture["cases"])
```

`generate_cases` also accepts a Python list of tool dictionaries or a
dictionary with a `tools` key. `save_fixture(..., force=True)` is the
equivalent of the CLI's `--force`. Invalid listings or fixtures raise
`CaseforgeError`.

To report an offline schema failure for each individual case in pytest:

```python
import pytest

from mcp_caseforge import check_cases, load_fixture, load_tools

TOOLS = load_tools("tools.json")
CASES = load_fixture("cases.json")["cases"]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_case_still_matches_schema(case):
    single_case = {"format_version": 1, "cases": [case]}
    assert check_cases(TOOLS, single_case) == 1
```

This example **does not call the MCP server**. If you later choose to test
runtime behavior, feed *reviewed* arguments to your existing MCP client and a
controlled test server. Decide the expected response and side-effect policy
yourself; even a schema-valid generated case can modify data when executed.

## Description-based review candidates

The only natural-language pattern currently recognized is:

```text
<later_field> must be after <earlier_field>
```

Both named fields must occur in the schema as `string` fields with
`format: date`. The baseline is adjusted to an ordered date pair when
possible; a reversed pair is marked `review` **only if it remains valid under
the JSON Schema**. For the `find_orders` example:

```text
Baseline: start_date=2026-01-01, end_date=2026-01-02
Review:   start_date=2026-01-02, end_date=2026-01-01
```

Natural-language descriptions can be incomplete or ambiguous. Treat this
candidate as a prompt to write a *human-approved* behavior test, not as proof
that the tool should reject those dates.

## Scope and safety

| Topic | Current behavior |
| --- | --- |
| Network/server access | None; inputs are local JSON files or Python objects. |
| Tool execution | None, including in `check` and the supplied pytest example. |
| AI/model calls | None; descriptions use only the narrow rule above. |
| Schema validation | Uses `jsonschema`'s draft 2020-12 validator and format checker. |
| Local `$ref` | JSON Pointer references are supported with a recursion limit. Remote references and several advanced referencing features are rejected. |
| Instance synthesis | Best-effort for common scalars, enums, examples/defaults, simple arrays and required nested objects; some local refs and composition branches work. |
| Complex rules | Arbitrary regex patterns, general cross-field conditions, custom formats, and most prose rules are **not** generated. |
| Unsupported base schema | Generation stops with an error rather than claiming a guessed input is valid. |

This is **not** a complete JSON Schema example generator or a semantic test
framework. Even for supported schemas, valid examples are provisional, and the
number of cases is bounded. Snapshot and fixture files can contain sensitive
values; review them before sharing or committing.

## Repository layout

```text
pyproject.toml                 Package metadata and CLI entry point
src/mcp_caseforge/
  schema.py                   Load/validate tool listings and schemas
  generator.py                Generate bounded, deterministic candidates
  fixtures.py                 Read/write fixtures; offline classification check
  cli.py                      generate and check commands
  __init__.py                 Public Python API
  __main__.py                 python -m mcp_caseforge entry point
examples/
  tools.json                  Sample tools/list response
  cases.json                  Sample generated fixture for review
  test_tool_schemas.py        Offline pytest example
tests/                        Package and CLI tests
plan.md                       Initial implementation plan
```

`conversation.md` is a **local, gitignored continuation note**, not part of
the package or published documentation.

## Development and verification

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m pytest -q examples/test_tool_schemas.py
python -m build
```

The test suite exercises generation, CLI behavior, schema drift, fixture
checking, and unsupported inputs. The build command produces a source
distribution and a wheel in `dist/`. No server or API credentials are required.

## License

MIT; see `LICENSE`. This repository is a standalone package; it does not copy
or depend on `pytest-mcp-tools`.
