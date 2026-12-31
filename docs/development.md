# Develop and contribute

MCP Caseforge is a small Python package: Python 3.10+, `jsonschema` at
runtime, setuptools for builds, and pytest for tests. No MCP service or AI
credentials are needed.

## Repository layout

```text
pyproject.toml                 Metadata, dependencies, CLI entry point
src/mcp_caseforge/
  schema.py                   Read tool listings, validate schemas
  generator.py                Generate bounded, deterministic candidates
  fixtures.py                 Read/write fixtures, offline schema checks
  cli.py                      generate / check commands
  __init__.py                 Public Python API
  __main__.py                 python -m mcp_caseforge
tests/                        Unit and CLI tests
examples/                     Sample listing, fixture, offline pytest test
docs/                         Public task-based guides
roadmap.md                    Priorities and longer-term ideas
```

The public README is displayed on GitHub and included in PyPI release
metadata. The workflow in `.github/workflows/tests.yml` runs tests and
build/checks on configured Python versions; it **does not publish** a
release.

## Local setup with uv

From the repository root:

```bash
# Only create .venv if it does not already exist:
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -e '.[dev]'
```

Creating an environment over an existing `.venv` may replace it and remove
the installed dependencies. On Windows use `.venv\Scripts\python.exe` for
the `--python` path and the equivalent Scripts executables below.

Run the checks:

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q examples/test_tool_schemas.py
.venv/bin/mcp-caseforge check examples/tools.json examples/cases.json
uv build --clear
.venv/bin/twine check dist/*
```

Building creates a wheel and source distribution in `dist/`. Tests running
against repository source are useful but not enough to catch every packaging
problem: before a release, also install the built wheel in a **fresh**
environment and try the CLI and Python import.

## Making changes

1. Start from a reproducible, sanitized tool listing or issue description.
2. Change one behavior at a time; add a focused test for it.
3. Keep generation deterministic and bounded. Validate a purportedly valid
   or invalid candidate against the schema before presenting it as such.
4. Preserve the distinction between *schema classification* and real
   behavior. Never add an implicit live tool call.
5. Run the suite, example test, and packaging checks above. Update the
   README/docs and [roadmap](../roadmap.md) if the change affects them.
6. Review `git diff` and `git status` before submitting a pull request.

For bug reports or features, read [CONTRIBUTING.md](../CONTRIBUTING.md).
When publishing a new release, use a fresh version number; do not re-upload
changed files under an existing PyPI version. The first public release
(`0.1.0`) has already been published.
