# How MCP Caseforge works: a code-reading tour

This guide connects **one command** to the functions that produce its JSON
output. Read [the learning path](learning-path.md) first if you have not run
the sample. Caseforge works on a **saved file**: there is no client, server
connection, LLM request, or hidden tool execution.

## Start with the input, not the implementation

Open [`examples/tools.json`](../examples/tools.json). It is an object with a
`tools` array. The sample tool `find_orders` has:

- a unique `name` and a `description`;
- an `inputSchema` with `type: object`, properties, and a `required` list;
- three required fields, `customer_id`, `start_date`, and `end_date`;
- one optional field, `status`;
- a narrow description rule: `end_date must be after start_date`.

An input is **JSON-Schema-valid** if it satisfies `inputSchema`. That does
*not* imply it is safe to send to a real tool or satisfies business rules.
Learn the precise labels in [CLI and fixtures](cli-and-fixtures.md).

## Trace `generate` end to end

```text
pyproject.toml [project.scripts] ────────┐
python -m mcp_caseforge (__main__.py) ──┴─> cli.main(...)
                                              │
saved tools.json ──> schema.load_tools(...) ──┤
                                              v
                                  generator.generate_cases(...)
                                              │
                                    fixtures.save_fixture(...)
                                              v
                                           cases.json
```

1. In [`pyproject.toml`](../pyproject.toml), `[project.scripts]` maps the
   installed `mcp-caseforge` command to `mcp_caseforge.cli:main`. Running
   `python -m mcp_caseforge` calls the same `main` via
   [`__main__.py`](../src/mcp_caseforge/__main__.py).
2. [`cli.py`](../src/mcp_caseforge/cli.py) uses `argparse` to decide between
   `generate` and `check`. It reads local paths; it never fetches schemas.
3. [`schema.py`](../src/mcp_caseforge/schema.py) loads JSON, checks names and
   object input schemas, validates Draft 2020-12 schema structure with
   `jsonschema`, and rejects unsupported remote references and related
   constructs. It raises `CaseforgeError` for invalid input.
4. [`generator.py`](../src/mcp_caseforge/generator.py) first finds a
   schema-valid base input, then proposes missing-field, invalid-field,
   optional-field, and optional-field-pair candidates. It proposes a `review`
   candidate only for the recognized date-order phrase. Each candidate is
   checked with `is_valid` before being labeled and returned; duplicate cases
   are removed and `max_cases` limits results **per tool** (default 32).
   If it cannot invent a valid base input, it raises rather than pretending
   a guess is valid.
5. [`fixtures.py`](../src/mcp_caseforge/fixtures.py) writes a JSON object
   with `format_version: 1` and a `cases` list. `save_fixture` refuses to
   overwrite an existing file unless `force=True` or CLI `--force` is given.
6. `cli.py` reports counts, or exits with code `2` on `CaseforgeError`.

Read [`examples/cases.json`](../examples/cases.json): for the current sample
there are 10 saved cases (2 `schema_valid`, 7 `schema_invalid`, 1 `review`).
The `review` case **passes the schema** even though its reversed dates
*might* violate the description. It is a suggestion for a human, not an
assertion about runtime behavior. Do not send generated cases to a live
service automatically.

## Trace `check` end to end

```text
tools.json ──> load_tools(...) ─────────┐
                                       ├──> fixtures.check_cases(...) ──> count or error
cases.json ──> fixtures.load_fixture(...)┘
```

`load_fixture` checks the top-level fixture format. `check_cases` checks case
IDs, tool names, expectation labels, JSON-object arguments, and each
classification against the **current** schema. It returns the count checked
or raises `CaseforgeError` on the first error. `review` means
schema-valid-for-checking, **not** that prose semantics were verified.

To see schema drift without changing any files, try the in-memory experiment
in [learning path checkpoint 4](learning-path.md). To see how to parametrize
one check per case in pytest, use the [Python API guide](python-api.md).

## How the Python API and tests fit together

[`__init__.py`](../src/mcp_caseforge/__init__.py) exports
`load_tools`, `generate_cases`, `save_fixture`, `load_fixture`,
`check_cases`, and `CaseforgeError`. This is the **public API**; helper
functions whose names start with `_` inside generator.py are implementation
details, not promised public imports.

- [`tests/test_generator.py`](../tests/test_generator.py) checks candidate
  generation, local references, validation, determinism, bounds, and drift.
- [`tests/test_cli.py`](../tests/test_cli.py) checks command exit codes,
  saved files, overwrite refusal, and malformed input.
- [`examples/test_tool_schemas.py`](../examples/test_tool_schemas.py) uses
  saved example JSON and the public API for an offline pytest demonstration.
- [`.github/workflows/tests.yml`](../.github/workflows/tests.yml) installs
  the dev extra, runs those tests and example test on Python 3.10–3.13,
  builds wheel and sdist, and runs `twine check`. It **does not publish**.

If you change candidate generation, start with a small regression test in
`tests/test_generator.py`; if you change CLI behavior, test `tests/test_cli.py`.
If you change the public API, file format, or safety story, update the
[API guide](python-api.md), [fixture reference](cli-and-fixtures.md), and/or
[scope guide](scope-and-safety.md). For a full edit/review sequence see
[development](development.md).

## The difference between source, build, and release

```text
Editable install (-e '.[dev]') → run local tests against your working source
uv build → wheel + source distribution in dist/
Fresh environment + wheel install → check what a user will actually import
TestPyPI → rehearsal; PyPI → public package download
Git tag + GitHub Release → identify/announce source for a released version
```

In `pyproject.toml`, `[build-system]` selects setuptools; `[project]` holds
version, Python requirement, runtime dependency on `jsonschema`, and README
metadata; `[project.optional-dependencies]` adds developer tools. The
`src/` layout is configured by `[tool.setuptools.packages.find]`. The root
README stays in place because `[project].readme` names it.
[`MANIFEST.in`](../MANIFEST.in) excludes local private note filenames from
source archives; `.gitignore` prevents accidental Git staging of them.
**Neither is a substitute for inspecting the actual wheel and sdist** before
a future upload. See private `docs/package_info.md` if it exists locally, or
the public [development](development.md) and
[maintainer](maintainer-guide.md) guides.

## Questions to check your understanding

1. Which file turns the installed `mcp-caseforge` command into Python code?
2. Where would you reject an unsupported tool schema? Where would you
   improve the error shown in the CLI?
3. Why is `review` not a failed schema check?
4. Why can editable-install tests pass even if a built wheel is incomplete?
5. If adding one CLI flag, which implementation, test, and reference files
   should you consider?

You can find each answer above without running a real MCP server.
