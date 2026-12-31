# Getting started

This guide takes you from a saved MCP tool listing to a fixture you can check
offline. If you prefer a shorter introduction, start with the
[README](../README.md).

## 1. Install the package

Use **Python 3.10 or later**. Pick a method that matches how you will use it:

| Goal | Command |
| --- | --- |
| Use the CLI as a standalone tool | `uv tool install mcp-caseforge` |
| Add the CLI and Python API to an existing uv project | `uv add mcp-caseforge` |
| Install in your active Python environment | `python -m pip install mcp-caseforge` |

For an uv project, prefix commands with `uv run`, such as
`uv run mcp-caseforge --help`. An isolated `uv tool install` is good for the
CLI, but it does not make imports available to unrelated Python environments.
Do not publish secrets or customer data in examples.

## 2. Export a tool listing

Caseforge reads local JSON; **it does not fetch schemas from a server**.
Export the `tools/list` result from your own MCP server and save the JSON as
`tools.json`. It accepts either an object with a `tools` array or the array
itself.

An example `tools.json`:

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

Each tool needs a unique nonempty `name` and an object-valued `inputSchema`.
Caseforge validates the schemas before attempting to generate inputs. See
[scope and safety](scope-and-safety.md) for supported constraints.

## 3. Generate, inspect, and check

From the directory with `tools.json`:

```bash
mcp-caseforge generate tools.json --output cases.json
mcp-caseforge check tools.json cases.json
```

If installed with `uv add`, run `uv run mcp-caseforge` in place of
`mcp-caseforge` in those commands. The output directory must already exist.
The `generate` command will not overwrite an existing file unless you pass
`--force`; **read and edit your fixture before committing it**.

`check` verifies that each case's claimed classification still agrees with
the *current* schema. It does not invoke your tools or check real-world
business behavior. You can run it in CI after updating tool schemas:

```bash
mcp-caseforge check tools.json cases.json
```

Use a sanitized listing and fixture in CI. Exit code `0` means schema checks
passed; `2` means a malformed input or a schema mismatch.

## 4. Try the repository example

If you cloned the repository, it includes
[`examples/tools.json`](../examples/tools.json) and a reviewed
[`examples/cases.json`](../examples/cases.json). From the repo root:

```bash
mcp-caseforge generate examples/tools.json --output /tmp/caseforge-cases.json
mcp-caseforge check examples/tools.json /tmp/caseforge-cases.json
```

The example generates **10 cases** (2 valid, 7 invalid, 1 review), then
checks those 10 cases without contacting a server. Choose another output path
on platforms without `/tmp`. If the file already exists and you intend to
regenerate it, delete the old file or explicitly pass `--force`.

Want to write offline pytest checks with fixtures? Continue to
[Python API and pytest](python-api.md). For CLI options and fixture semantics,
see [CLI and fixtures](cli-and-fixtures.md).
