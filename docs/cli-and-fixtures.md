# CLI and fixture reference

Caseforge provides two commands:

```text
mcp-caseforge generate TOOLS_JSON --output CASES_JSON [--max-cases N] [--force]
mcp-caseforge check TOOLS_JSON CASES_JSON
```

It also runs as `python -m mcp_caseforge` in the environment where it is
installed.

## Generate

```bash
mcp-caseforge generate tools.json --output cases.json
```

| Option | Meaning |
| --- | --- |
| `--output PATH` | Required output path. Its parent directory must already exist. |
| `--max-cases N` | Maximum number of cases **per tool**, default `32`. Must be a positive integer. |
| `--force` | Allow overwriting an existing fixture. Use with care after hand-editing cases. |

Generated cases are deterministic for the same input listing and options.
Case IDs are generated in sequence per tool and **may change** if the listing
changes. The generator tests each candidate against its schema before
including it and stops with a clear error if it cannot create a schema-valid
baseline. It generates candidates, not a complete test suite.

## Fixture format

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

`id` is a unique, nonempty case label. `tool` refers to a tool name in the
listing; `arguments` is a JSON object. `reason` explains how the candidate
was generated. You can edit the arguments, add hand-written cases, and keep
reviewed fixtures in version control as long as they contain no sensitive
data.

| `expected` | Schema check | What is **not** implied |
| --- | --- | --- |
| `schema_valid` | Arguments satisfy `inputSchema`. | The tool succeeds when called. |
| `schema_invalid` | Arguments do not satisfy `inputSchema`. | The tool rejects the call in a particular way. |
| `review` | Arguments satisfy `inputSchema`; Caseforge noticed a narrow description-based date rule. | The description was perfectly understood or the server will reject the call. |

## Check

```bash
mcp-caseforge check tools.json cases.json
```

`check` verifies the fixture version, case shape, unique IDs, known tool
names, and whether `expected` still matches the **current** schema. It exits
`0` on success and `2` on an error or mismatch, so it fits an offline CI job.
For example, if a field changes from `string` to `integer`, a previously
valid string case may fail. An invalid case can also become valid after a
schema change.

**Important:** A passing `check` says nothing about live tool behavior or
whether a `review` case actually violates a business rule. Neither command
connects to a server or invokes an MCP tool.

Read [scope and safety](scope-and-safety.md) for generation coverage and
limitations, or [Python API and pytest](python-api.md) for code examples.
