# MCP Caseforge

**Generate reviewable test inputs for MCP tools instead of writing every case by hand.**

Caseforge reads a saved MCP `tools/list` response, proposes JSON fixtures for
**schema-valid**, **schema-invalid**, and selected **human-review** cases, then
checks those fixtures against your tool schemas. It is a small Python library
and command-line tool; it works **offline** and never calls your tools.

> **Scope:** These are *candidate inputs*, not automatically executed tests or
> proof that a real tool behaves correctly. Review fixtures before using them
> with a live server.

## Why use it?

| Repetitive work | What Caseforge does |
| --- | --- |
| Hand-write a valid input for each tool | Suggests a schema-valid starting point. |
| Try missing fields and wrong values | Suggests schema-invalid cases where it can verify they are invalid. |
| Check combinations of optional fields | Suggests individual and pairwise **field-presence** cases, within a limit. |
| Update fixtures when a schema changes | Checks saved cases against the current schema; failures can flag drift. |

**Offline by default** · **Deterministic output** · **Reviewable JSON fixtures** ·
**CLI + Python API**

## Install

Requires **Python 3.10+**. Choose one method:

```bash
# Install the CLI in an isolated environment (uv):
uv tool install mcp-caseforge

# OR add it to a project managed by uv (also enables Python imports there):
uv add mcp-caseforge

# OR install into your active Python environment:
python -m pip install mcp-caseforge
```

If you use `uv add`, prefix the CLI with `uv run`, for example
`uv run mcp-caseforge --help`. If you use `uv tool install`, the `mcp-caseforge`
command is available on your PATH after uv's tool-directory setup. To import
`mcp_caseforge` from your own Python code, add it to **that code's environment**
using `uv add` or pip; a separate uv tool environment is for the CLI.

## Try it in one minute

After installing the CLI, save a small tool listing as `tools.json`:

```json
{
  "tools": [
    {
      "name": "greet",
      "inputSchema": {
        "type": "object",
        "properties": {
          "name": {"type": "string", "minLength": 1},
          "excited": {"type": "boolean"}
        },
        "required": ["name"],
        "additionalProperties": false
      }
    }
  ]
}
```

Run these commands from the directory containing `tools.json` (for a uv
project, use `uv run mcp-caseforge` instead of `mcp-caseforge`):

```bash
mcp-caseforge generate tools.json --output cases.json
mcp-caseforge check tools.json cases.json
```

`cases.json` contains cases you can review and edit. For example, the first
case is a valid starting point:

```json
{
  "id": "greet:001",
  "tool": "greet",
  "expected": "schema_valid",
  "reason": "required fields",
  "arguments": {"name": "x"}
}
```

The generated file also contains missing-required and wrong-type candidates,
plus an example with the optional `excited` field. `check` verifies the saved
cases' schema classifications without connecting to an MCP server. To rerun
generation **and replace** a file you have already edited, explicitly pass
`--force`; otherwise Caseforge refuses to overwrite it.

> **Already in this repo?** Try `examples/tools.json` and the reviewed
> `examples/cases.json`, or run the offline example test:
> `uv pip install --python .venv/bin/python -e '.[dev]'` followed by
> `.venv/bin/python -m pytest -q examples/test_tool_schemas.py`.

## Use it from Python

Install it **in the Python environment running this code**, then:

```python
from mcp_caseforge import check_cases, generate_cases, load_tools

tools = load_tools("tools.json")
cases = generate_cases(tools)
fixture = {"format_version": 1, "cases": cases}
assert check_cases(tools, fixture) == len(cases)
```

`schema_valid` means valid against the declared JSON Schema, **not** that a
server call will succeed. `schema_invalid` means invalid against that schema,
**not** that a server rejects it in any particular way. `review` marks a
schema-valid suggestion from a narrowly supported date-order description;
it needs human judgment. See the [fixture guide](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/cli-and-fixtures.md)
for the full format and `pytest` example.

## Documentation

| Start here | What you will find |
| --- | --- |
| [Learn by doing](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/learning-path.md) | Guided local setup, first fixture, schema-drift experiment, success checks, and troubleshooting. |
| [Build a practice package](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/package-from-scratch.md) | Create, test, build, and install a tiny package safely in `/tmp`, without publishing. |
| [How it works](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/architecture.md) | Follow a saved listing through the CLI, generator, fixtures, tests, and build. |
| [Getting started](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/getting-started.md) | Install options, your first tool listing, and a walkthrough with the repository examples. |
| [CLI and fixtures](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/cli-and-fixtures.md) | Commands, options, fixture format, classification and schema-drift checks. |
| [Python API and pytest](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/python-api.md) | Library functions and an offline per-case pytest pattern. |
| [Scope and safety](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/scope-and-safety.md) | Supported generation, date-rule review candidates, limitations, and safeguards. |
| [Development](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/development.md) | Repository layout, local tests/builds, and contribution workflow. |
| [Maintainer guide](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/maintainer-guide.md) | Repository upkeep, contributor triage, security, CI, and release routines. |
| [Roadmap](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/roadmap.md) | Shipped features, next priorities, and non-goals. |

`docs/` and `examples/` live in the public GitHub repository; they are not
fetched automatically when you install the package from PyPI. The examples
above are self-contained so you can try the published package without cloning.

## Limits you should know before using it

- Caseforge **does not connect** to an MCP server, execute tools, call an AI
  model, or verify business rules. Running generated inputs yourself against
  a live server may have side effects.
- Generation is best-effort for supported JSON Schema features. It does not
  synthesize examples for arbitrary regexes, complex cross-field rules, or
  every JSON Schema feature. Unsupported base schemas fail rather than being
  presented as valid.
- Review snapshots and fixtures before committing them; they may contain
  private data. Case IDs can change if the tool listing changes.

See [scope and safety](https://github.com/saichandra1199/mcp-caseforge/blob/main/docs/scope-and-safety.md)
for precise supported behavior.

## Contributing and license

Bug reports, sanitized example schemas, and small focused improvements are
welcome. Read [CONTRIBUTING.md](https://github.com/saichandra1199/mcp-caseforge/blob/main/CONTRIBUTING.md)
before opening a pull request. The package is MIT licensed; see
[LICENSE](https://github.com/saichandra1199/mcp-caseforge/blob/main/LICENSE).
