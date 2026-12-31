# Build a tiny Python package from scratch (safe practice)

Before publishing another Caseforge version, try the entire Python packaging
loop **without touching this repository or PyPI**. This guided exercise
creates a tiny local-only package in a temporary directory, installs it
editable for development, tests it, builds wheel/sdist files, and installs
the wheel in a fresh environment. You do **not** need a GitHub or PyPI
account for the exercise.

Use a Linux/macOS shell with `uv` and Python 3.12 available. The initial
install/build can require internet to download `pytest` and setuptools.
If a sandbox makes uv's home cache read-only, set
`export UV_CACHE_DIR=/tmp/caseforge-practice-uv-cache` in **this shell**
before starting; that does not fix missing internet/DNS access. Resume the
exercise in a network-enabled terminal if dependency downloads fail.
For Windows paths and project-specific commands, use
[development](development.md) instead. Paste **one block at a time** into
the same shell so the `PRACTICE_DIR` variable remains available.

## 1. Create an isolated scratch project

Run this from anywhere. `mktemp -d` chooses a fresh directory so you do not
overwrite your Caseforge checkout:

```bash
PRACTICE_DIR="$(mktemp -d)"
cd "$PRACTICE_DIR"
mkdir -p src/caseforge_practice tests
pwd
```

Keep the printed path: all later commands run in this *scratch* project, not
in the real repository. If you want to return to the real project afterward,
use `cd /path/to/your/mcp-caseforge-checkout` (the directory containing its
`examples/` and `pyproject.toml`).

## 2. Tell Python how to build and install it

Create `pyproject.toml`:

```bash
cat > pyproject.toml <<'TOML'
[build-system]
requires = ["setuptools>=77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "caseforge-learning-example"
version = "0.0.1"
description = "Local packaging practice; do not publish"
readme = "README.md"
requires-python = ">=3.10"
dependencies = []

[project.scripts]
cf-practice = "caseforge_practice:main"

[project.optional-dependencies]
dev = ["pytest>=8"]

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
TOML
printf '%s\n' '# Packaging practice' 'A local-only example; do not upload.' > README.md
```

- `[build-system]` tells build tools to use setuptools.
- `[project]` names and versions the **distribution** (the thing an
  installer installs); `readme` refers to a real file in this directory.
- `[project.scripts]` creates a CLI command whose target is
  `caseforge_practice.main`.
- `where = ["src"]` tells setuptools where to look for the importable
  package.
- `dev` lists tools for **developing**, not requirements for every user.

The distribution name has hyphens (`caseforge-learning-example`), the
Python import name uses an underscore (`caseforge_practice`), and the CLI
name can be different (`cf-practice`). Caseforge itself follows the same
idea: install `mcp-caseforge`, import `mcp_caseforge`, run
`mcp-caseforge`. This scratch name is only for learning; **do not publish
it**.

## 3. Write a function, CLI entry point, and test

```bash
cat > src/caseforge_practice/__init__.py <<'PY'
def greet(name: str) -> str:
    return f"Hello, {name}!"


def main() -> None:
    print(greet("developer"))
PY

cat > tests/test_greet.py <<'PY'
from caseforge_practice import greet


def test_greet():
    assert greet("developer") == "Hello, developer!"
PY
```

The presence of `__init__.py` makes `caseforge_practice` the import package.
The test imports the *package*, rather than copying the function into the
test file. In the real Caseforge repository, the functions are split between
`schema.py`, `generator.py`, `fixtures.py`, and `cli.py` instead of one tiny
file; see [the architecture tour](architecture.md).

## 4. Install editable and verify local development

```bash
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -e '.[dev]'
.venv/bin/python -m pytest -q
.venv/bin/cf-practice
.venv/bin/python -c "from caseforge_practice import greet; print(greet('tester'))"
```

**Expected:** 1 test passes, the CLI prints `Hello, developer!`, and the
import prints `Hello, tester!`. If `cf-practice` is missing, check that
`uv pip install` targeted **this** `.venv` and that you did not replace it
after installing.

`-e` means *editable*: local edits to the importable code are available to
your test environment. It does **not** prove that a release archive has all
the required files.

## 5. Build wheel and source distribution, then test the wheel

```bash
uv build --clear
ls -lh dist/
```

**Expected:** one `.whl` and one `.tar.gz` for `0.0.1` in `dist/`. A **wheel**
is ready for installation; the **source distribution** (sdist) contains the
source and metadata needed for building. `--clear` replaces this scratch
project's previous `dist/` outputs; never run it in a release directory
without checking which artifacts you are replacing.

Inspect the archives, not only the filenames:

```bash
.venv/bin/python - <<'PY'
from pathlib import Path
from tarfile import open as tar_open
from zipfile import ZipFile

wheel, = Path("dist").glob("*.whl")
source, = Path("dist").glob("*.tar.gz")
with ZipFile(wheel) as archive:
    print("Wheel files:", archive.namelist())
with tar_open(source) as archive:
    print("Source archive files:", archive.getnames())
PY
```

Look for `caseforge_practice/__init__.py` in the wheel and source package
files in the sdist. Now install the built **wheel** into a *different*
environment, so an editable install cannot accidentally hide a bad wheel:

```bash
CONSUMER_DIR="$(mktemp -d)"
uv venv "$CONSUMER_DIR/.venv" --python 3.12
uv pip install --python "$CONSUMER_DIR/.venv/bin/python" dist/*.whl
"$CONSUMER_DIR/.venv/bin/cf-practice"
"$CONSUMER_DIR/.venv/bin/python" -c \
  "import caseforge_practice; print(caseforge_practice.__file__)"
```

**Expected:** the CLI prints `Hello, developer!` again, and the import path
points under **`$CONSUMER_DIR/.venv/.../site-packages/`**, *not* your scratch
`src/`. If the import fails, check build configuration and wheel contents;
do not jump straight to an upload. This is why the real package's release
procedure asks for clean-environment install checks too.

## 6. Map the exercise back to MCP Caseforge

| Scratch project | Real repository |
| --- | --- |
| `pyproject.toml` with setuptools and CLI | [`../pyproject.toml`](../pyproject.toml) sets metadata, dependencies, `mcp-caseforge` command, and `src/` discovery. |
| `src/caseforge_practice/__init__.py` | [`src/mcp_caseforge/`](../src/mcp_caseforge/__init__.py) holds the public API and implementation modules. |
| `tests/test_greet.py` | [`tests/`](../tests/test_generator.py) checks generation and CLI behavior. |
| `README.md` | [`../README.md`](../README.md) explains the package and becomes the PyPI project description at upload. |
| `dist/*.whl` and `dist/*.tar.gz` | A release build produces installable files; see [development](development.md) for checks. |
| Scratch CLI `cf-practice` | Real CLI `mcp-caseforge generate` / `check`, described in [CLI and fixtures](cli-and-fixtures.md). |

**Do not publish the scratch project or upload `0.1.0` again.** A PyPI
release, GitHub tag, security review, and repository maintenance are
additional steps beyond "it works locally"; read the public
[maintainer guide](maintainer-guide.md). If you are this repository's
maintainer, the private `docs/package_info.md` contains a detailed
**next-version** release walkthrough.

For the wider Python packaging rules and commands as they evolve, consult
the official [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
and [uv package build guide](https://docs.astral.sh/uv/guides/package/).
