# Scope, limitations, and safety

Caseforge saves work by generating **candidate inputs** for MCP tools. It is
not a comprehensive JSON Schema instance generator and does not know whether
the real tool will accept, reject, or act safely on an input.

## Current generation coverage

- A schema-valid baseline using required fields, if Caseforge can synthesize
  one.
- Cases missing individual required fields.
- An invalid mutation for a field where a simple change can be verified
  against the schema.
- Valid cases adding each optional field and pairs of optional fields where
  examples can be made. This covers *presence*, not every combination of
  possible values.
- A schema-valid `review` candidate for one specifically recognized
  description-based date-order pattern.

Generation is deterministic for the same listing and options, with a
per-tool maximum (default 32) to keep output bounded. A small limit can
exclude later combinations. Unsupported base schemas cause generation to
fail rather than pretend a guessed input is valid.

## What schema checking means

| Label | What the check does | What it cannot guarantee |
| --- | --- | --- |
| `schema_valid` | Validates against `inputSchema` using `jsonschema`. | That the real tool succeeds or the arguments are safe. |
| `schema_invalid` | Confirms the input does *not* satisfy `inputSchema`. | How a real server responds to it. |
| `review` | Checks schema validity only. | Whether the guessed prose rule is correct. |

The schema reader supports **JSON Schema Draft 2020-12**. It uses a format
checker and supports local JSON Pointer `$ref` with a recursion limit.
Remote references, schema anchors and some advanced reference forms are
rejected. Instance synthesis is best-effort for common scalar values, enums,
examples/defaults, simple arrays and required nested objects, and some local
references and composition branches.

General cross-field conditions, arbitrary regex patterns, custom formats,
most prose rules, and many advanced schema constructs are **not** generated.
Validation and example synthesis have different levels of support: a schema
may be valid JSON Schema yet too complex for Caseforge to invent a useful
baseline.

## Human-review suggestions from descriptions

The only natural-language pattern currently recognized is:

```text
<later_field> must be after <earlier_field>
```

Both names must refer to `string` fields with `format: date`. If possible,
Caseforge adjusts the baseline to use ordered dates and creates a reversed
date pair as a `review` case **only if the pair stays schema-valid**. Example:

```text
Baseline: start_date=2026-01-01, end_date=2026-01-02
Review:   start_date=2026-01-02, end_date=2026-01-01
```

This suggestion is **not** a semantic test assertion. A tool description can
be incomplete, ambiguous, or misleading. Check with a human before writing
a test for the actual server behavior.

## Safety checklist

1. Save a tool listing yourself; the package does not fetch schemas or access
   the network.
2. Use sanitized, non-production data. Tool descriptions, examples, snapshots,
   and generated fixtures may contain secrets or customer information.
3. Review every generated case, especially placeholders such as `"x"` and
   dates, before sharing or committing a fixture.
4. Never assume a schema-valid argument is safe to execute. Real tools can
   modify data or call external services. Caseforge itself **does not execute
   tools**.
5. Do not use a passing offline check as evidence of business correctness.

Caseforge has **no AI/model calls, MCP server connections, or live tool
execution**. Those limitations are intentional. For usage, return to the
[README](../README.md) or [getting started](getting-started.md).
