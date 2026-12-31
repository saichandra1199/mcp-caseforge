# Learn MCP Caseforge by doing

This is a self-guided route for someone who has written a little Python but
has never maintained a Python package. Work through the checkpoints **in
order**; each one says what to run, what you should see, and what to read next.
If you only want to use Caseforge, stop after checkpoint 2. If you want to
contribute, continue to checkpoint 5.

> Caseforge reads **saved** MCP tool definitions and generates **candidate**
> JSON inputs. It does not connect to a server, execute tools, or test
> business behavior. Use only sanitized example data.

## Before you begin: four terms

- **Tool listing:** JSON describing one or more MCP tools and their
  `inputSchema`s; [`examples/tools.json`](../examples/tools.json) is one.
- **Schema:** rules for the shape of a tool's input; for example, a required
  `customer_id` string. A valid schema does not guarantee a real tool call is
  safe or successful.
- **Fixture:** a saved JSON file of cases and their expected *schema*
  classifications; [`examples/cases.json`](../examples/cases.json) is one.
- **Editable install:** installs this local project's Python package into a
  development environment. After editing code under `src/`, you can test it
  without rebuilding a wheel each time.

Need more definitions? Public readers can use the
[development guide](development.md) and the
[Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
instead. Maintainers with this local checkout can also consult the private
`docs/package_info.md` glossary through `central.md`.

## Checkpoint 1 — Set up your development environment

**Where:** the root of a local checkout (the directory containing
`pyproject.toml`). **Needs:** `uv`, an available Python 3.12 interpreter,
and internet access for the initial dependency install. Project metadata
allows Python 3.10+; the current CI matrix tests 3.10–3.13. Commands below
assume a Linux/macOS terminal; see [development](development.md) for Windows
paths.

```bash
pwd
test -f pyproject.toml && test -f examples/tools.json
uv --version
```

The `test` command prints nothing and succeeds if you are in the right
directory. If `uv` is missing, follow its
[official installation instructions](https://docs.astral.sh/uv/getting-started/installation/).
Only if `.venv` **does not exist**, create it:

```bash
uv venv .venv --python 3.12
```

Do not answer **yes** to uv's *replace the existing environment?* prompt
unless you intend to remove everything already installed in `.venv`.
Install this repo and its development tools in that environment:

```bash
uv pip install --python .venv/bin/python -e '.[dev]'
.venv/bin/python -c "import mcp_caseforge; print(mcp_caseforge.__file__)"
.venv/bin/mcp-caseforge --help
```

**Success:** the import prints a path to this checkout's `src/mcp_caseforge`
for the editable install; help lists `generate` and `check`. If the import
fails, reinstall into **the same Python** using the `--python` argument
above. Do not confuse a separate `/tmp/` smoke-test environment or a
global `uv tool install` with this project's `.venv`.

**Learn next:** [why this project uses `src/` and `pyproject.toml`](architecture.md)
and [the public repository layout](development.md).

## Checkpoint 2 — Generate and inspect a fixture safely

From the same repository root, use a fresh temporary directory so you do not
overwrite the reviewed example fixture:

```bash
CASEFORGE_LEARN_DIR="$(mktemp -d)"
.venv/bin/mcp-caseforge generate examples/tools.json \
  --output "$CASEFORGE_LEARN_DIR/cases.json"
.venv/bin/mcp-caseforge check examples/tools.json \
  "$CASEFORGE_LEARN_DIR/cases.json"
```

**Success for the current sample:** `10 cases` written (2 valid, 7 invalid,
1 review), then `10 cases` checked; both commands state that no tools were
called. Read the result with a text editor or run:

```bash
.venv/bin/python -m json.tool "$CASEFORGE_LEARN_DIR/cases.json"
```

Find `format_version`, each case's `id`, `tool`, `arguments`, `expected`, and
`reason`. The first case has required fields; one case omits `customer_id`;
one `review` case reverses the dates. A `review` case is **schema-valid** and
needs a human to decide whether the prose rule is meaningful; `check` does
not check that rule. `--force` would overwrite an existing fixture, so do
not use it on a file you have reviewed and edited.

**Your turn:** Compare the generated file to `examples/cases.json`. Which
cases are invalid according to JSON Schema? Which case needs human judgment?
See [CLI and fixtures](cli-and-fixtures.md) for the answer and field details.

## Checkpoint 3 — Follow one request through the code

Open [the architecture walkthrough](architecture.md) alongside the code. In
order, find:

1. `pyproject.toml` → `[project.scripts]`: how the installed command reaches
   `mcp_caseforge.cli:main`.
2. `src/mcp_caseforge/cli.py` → `main`: parses `generate` or `check`.
3. `src/mcp_caseforge/schema.py` → `load_tools` / `normalize_tools`: parses
   and validates the saved listing.
4. `src/mcp_caseforge/generator.py` → `generate_cases`: proposes a baseline
   and bounded variations, checking each classification against the schema.
5. `src/mcp_caseforge/fixtures.py` → `save_fixture` / `check_cases`: writes
   JSON and verifies saved classifications offline.
6. `src/mcp_caseforge/__init__.py`: chooses which functions are public imports.

**Success:** you can explain why `check` can catch schema drift but cannot
prove that a server will reject invalid input. Use
[scope and safety](scope-and-safety.md) if this distinction is unclear.

## Checkpoint 4 — Run a tiny schema-drift experiment

This snippet only changes an in-memory **copy** of the sample listing.
It does not modify tracked files or call a server:

```bash
.venv/bin/python - <<'PY'
from copy import deepcopy
from mcp_caseforge import CaseforgeError, check_cases, load_fixture, load_tools

tools = load_tools("examples/tools.json")
fixture = load_fixture("examples/cases.json")
print("Before:", check_cases(tools, fixture))

changed = deepcopy(tools)
changed[0]["inputSchema"]["properties"]["customer_id"]["minLength"] = 2
try:
    check_cases(changed, fixture)
except CaseforgeError as exc:
    print("Schema drift detected:", exc)
else:
    raise AssertionError("Expected the old fixture to fail against the new schema")
PY
```

**Success:** it prints `Before: 10`, then `Schema drift detected: ...`. Why?
The saved baseline's `"x"` satisfies `minLength: 1`, but not `minLength: 2`.
This is a fixture/schema mismatch, **not** evidence about the live service.

## Checkpoint 5 — Test, make one small change, and share it

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q examples/test_tool_schemas.py
.venv/bin/mcp-caseforge check examples/tools.json examples/cases.json
```

**Success in the current checkout:** 18 package tests, one example test, and
10 checked sample cases. `tests/test_generator.py` covers generation and
schema drift; `tests/test_cli.py` covers commands and failures; the example
test reads the reviewed fixture. Test counts can change as the project grows.

For a **first contribution**, choose a small documentation correction or a
sanitized bug reproduction. Read the [change-and-Git workflow](development.md)
and [contribution guide](../CONTRIBUTING.md) before editing. A safe sequence
is: understand the task → add or edit one test if behavior changes → edit
code and docs → run the checks → review *exactly* what Git will commit →
open a pull request. The current working tree may already contain someone's
uncommitted changes; do **not** reset, overwrite, or stage them by accident.

**Success:** a focused diff, passing local checks, and a pull request that
explains the expected behavior and how you verified it. Local checks do not
replace the GitHub Actions result; inspect the actual run.

## Checkpoint 6 — Learn to maintain and release

Read [the maintainer guide](maintainer-guide.md) for issues, PR reviews, CI,
security, dependency updates, and a future-release checklist. If you have
the local private notes, read root `central.md` for the learning
index and `docs/package_info.md` for the detailed uv-first **next-version**
release walkthrough. Public contributors will not have
those ignored notes: the public maintainer guide and official packaging
documentation are their starting points.

**Stop before publishing:** `0.1.0` is already on PyPI. Do not rerun its upload,
move `v0.1.0`, or publish anything just to finish this lesson. A new release
requires a never-before-used version, green checks, reviewed artifacts, a
TestPyPI rehearsal, a clean PyPI install check, and matching tag/release.

## If you get stuck

| Symptom | First check |
| --- | --- |
| `pyproject.toml` or `examples/tools.json` missing | `pwd`: move to the repo root, not `docs/` or `/tmp/`. |
| `uv` not found | Install uv via its official instructions linked in checkpoint 1. |
| uv cannot write its cache / PyPI name lookup fails | In a restricted shell, set `UV_CACHE_DIR=/tmp/caseforge-uv-cache` and retry; a DNS/network failure still requires a network-enabled shell before dependencies can be installed. Do not call a failed install a completed setup. |
| `mcp-caseforge: No such file or directory` | Check `.venv/bin/mcp-caseforge`; an environment may have been replaced, so reinstall `-e '.[dev]'` into it. |
| `ModuleNotFoundError: mcp_caseforge` | Check which Python ran the command; install using `uv pip install --python .venv/bin/python -e '.[dev]'`. |
| Fixture already exists | Choose a new output path. Use `--force` only if you intend to destroy the old file. |
| Test runner works but build fails | See [development](development.md): building needs its setuptools backend; install build requirements in a network-enabled environment, and never describe a failed build as verified. |
| A link to a private note fails in a clone | That note is intentionally gitignored. Use the public guide linked alongside it. |
| PyPI upload or GitHub setting unclear | Stop before changing anything public; use private `docs/package_info.md` if available, the [public maintainer guide](maintainer-guide.md), and current official docs. Never paste a token into an issue or chat. |

## Learning goals: can you answer these without guessing?

1. What do `mcp-caseforge` (distribution/CLI) and `mcp_caseforge` (Python
   import) each refer to?
2. Why are `examples/` and `tests/` useful to developers but not the
   installable Python code under `src/`?
3. Which two commands generate and then check a fixture without using MCP?
4. Where would you add a test for a generator change? How would you verify
   an installed wheel separately from an editable install?
5. What do you inspect before staging Git changes, and why can't
   `.gitignore` alone protect an already tracked file or a release archive?
6. Why does a future PyPI upload need a **new** version?

The [architecture walkthrough](architecture.md),
[development workflow](development.md), and [maintainer guide](maintainer-guide.md)
contain the answers. The private local `docs/package_info.md` expands on
packaging and publication.
