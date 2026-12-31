# Develop and contribute

MCP Caseforge is a small Python package: Python 3.10+, `jsonschema` at
runtime, setuptools for builds, and pytest for tests. No MCP service or AI
credentials are needed.

**New to packages?** Work through [learn by doing](learning-path.md) first,
then use [the code-reading tour](architecture.md) to find the right file
for a change. This guide is the day-to-day development checklist.

## Repository layout

```text
README.md                      Public starting page; PyPI description
CONTRIBUTING.md                Public contribution guide
LICENSE                        MIT license
pyproject.toml                 Metadata, dependencies, CLI entry point
MANIFEST.in                   Source distribution exclusions
.gitignore                    Local-only files excluded from Git
.github/workflows/tests.yml   CI tests and build checks (no publishing)
src/mcp_caseforge/
  schema.py                   Read tool listings, validate schemas
  generator.py                Generate bounded, deterministic candidates
  fixtures.py                 Read/write fixtures, offline schema checks
  cli.py                      generate / check commands
  __init__.py                 Public Python API
  __main__.py                 python -m mcp_caseforge
tests/                        Unit and CLI tests
examples/                     Sample listing, fixture, offline pytest test
docs/
  learning-path.md            Guided first run, exercises, success checks
  architecture.md             One request traced through the source
  package-from-scratch.md      Local-only Python packaging practice
  getting-started.md          Installation and first fixture
  cli-and-fixtures.md         Command and fixture format reference
  python-api.md               Library and pytest usage
  scope-and-safety.md         Coverage and safety boundaries
  development.md              This contributor/developer guide
  maintainer-guide.md         Repository and release upkeep
  roadmap.md                  Current priorities and non-goals
  plan.md                     Historical implementation plan
```

The README and contribution guide stay at the root so visitors can find them;
`pyproject.toml` uses the root README for PyPI release metadata. Public guides
and the roadmap live in `docs/`. The workflow in `.github/workflows/tests.yml`
runs tests and build/checks on configured Python versions; it **does not
publish** a release. Private local notes are ignored by Git, so they are
not part of a public clone.

The installable Python code is in `src/mcp_caseforge/`, not `tests/` or
`examples/`. The tests exercise the library and CLI; examples teach usage.
`[project.scripts]` in `pyproject.toml` installs the command-line entry
point, while `__init__.py` exports the importable Python API.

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

Do not upload anything as part of a normal development check. The build
may need network access to obtain setuptools; if it fails, fix that
prerequisite and rerun rather than claiming a successful packaging check.
Before publishing, inspect the actual contents of *both* archives, not
just the Twine metadata result. For a full release procedure, use the
[maintainer guide](maintainer-guide.md) and the current official packaging
instructions; never re-upload version `0.1.0`.

## Making changes

1. Start from a reproducible, sanitized tool listing or issue description.
2. Change one behavior at a time; add a focused test for it.
3. Keep generation deterministic and bounded. Validate a purportedly valid
   or invalid candidate against the schema before presenting it as such.
4. Preserve the distinction between *schema classification* and real
   behavior. Never add an implicit live tool call.
5. Run the suite, example test, and packaging checks above. Update the
   README/docs and [roadmap](roadmap.md) if the change affects them.
6. Review `git diff` and `git status` before submitting a pull request.

For bug reports or features, read [CONTRIBUTING.md](../CONTRIBUTING.md).
When publishing a new release, use a fresh version number; do not re-upload
changed files under an existing PyPI version. The first public release
(`0.1.0`) has already been published.

### From issue to a reviewed change

1. **Read first.** Identify a user problem with a sanitized example, the
   expected result, and a test that could prove a fix. Search existing
   issues and check the [roadmap](roadmap.md); neither is a promise to build
   every requested feature.
2. **Locate the right file.** `schema.py` handles listing/schema input;
   `generator.py` proposes cases; `fixtures.py` loads, saves, and checks;
   `cli.py` parses arguments and reports errors. See
   [architecture](architecture.md) for the end-to-end flow.
3. **Add a regression test first if behavior changes.** For a generator
   defect use `tests/test_generator.py`; for a command error use
   `tests/test_cli.py`. A test should use a small *fake* schema, not a
   customer listing or a live MCP service.
4. **Make the smallest change.** Keep validation before labeling cases,
   the per-tool bound, deterministic ordering, and offline operation. If an
   existing fixture or public API must change, discuss compatibility and
   document a migration rather than silently breaking users.
5. **Verify and document.** Run the commands above. Update the matching
   CLI/API/safety guide and README example when behavior changes. For doc
   corrections, check local links and the example commands.
6. **Review what you will share.** Inspect your diff and the *staged* paths
   before committing. Do not commit virtual environments, `dist/`, tokens,
   sensitive schemas, or private local notes.

### Git without accidentally publishing local files

`git status --short --branch` is your first stop: `M` means modified, `D`
deleted, and `??` untracked. An untracked file will not be committed unless
you deliberately add it. A deleted root document plus a new file under
`docs/` can represent a move once the intended paths are staged.

**This checkout may already have unfinished, uncommitted work.** Do not run
`git reset --hard`, `git clean -fd`, or a broad `git add .` to make its status
look tidy. Understand and preserve the existing changes before creating a
new branch or staging anything. For a *new* task, after previous work is
handled and you are starting from an up-to-date `main`, use
`git switch -c docs/describe-your-change` for a documentation task (pick
a truthful branch name for code changes). `git branch --show-current`
should show your new branch, not `main`.

Once your own focused change is ready:

```bash
git status --short --branch
git diff --check
git add path/to/intended-public-file path/to/another-public-file
git diff --cached --name-only
git diff --cached --check
git diff --cached
```

Inspect the output of `git diff --cached`: **only** the files you intend to
publish should be there. If you staged the wrong file, use
`git restore --staged path/to/file` (this unstages it without discarding
your local edits). **Only if** the staged diff is right and
`git branch --show-current` shows your intended feature branch:

```bash
git commit -m "Describe the focused change"
git status --short --branch
git push -u origin "$(git branch --show-current)"
```

The commit command records the staged snapshot; `git push` sends that
branch to GitHub. In the GitHub repository, select **Compare & pull
request**, choose `main` as base, explain the problem and checks, and
inspect the actual Actions run before merging. If push fails, check
`git remote -v`, your signed-in account, and the branch name; do not put
credentials in the remote URL or in a message. The current CI uses pip
and Python 3.10–3.13; local uv setup and CI need not use the same installer
to run the same tests. Green local tests do not prove GitHub CI passed.

`.gitignore` does not remove a file that Git already tracks, and it does
not prove the file is absent from a build archive. Maintainers should check
`git check-ignore -v ...` for private local notes, `git ls-files` for tracked
paths, and wheel/sdist contents before a release. The `uv.lock` decision is
separate: ask the maintainer whether development should track a lockfile
instead of committing or ignoring it by accident.

### Diagnose common failures

| Symptom | What to try |
| --- | --- |
| Wrong `pwd`; example path missing | Run from the directory with `pyproject.toml`, `examples/`, and `src/`. |
| CLI missing after `uv venv` | Replacing `.venv` removed prior installs; rerun the `uv pip install ... -e '.[dev]'` command above. |
| Import fails under a different Python | Use `.venv/bin/python`; the Python used for imports must be the one where Caseforge is installed. |
| Generated fixture cannot be written | Check the parent directory exists and the file does not already exist; only use `--force` if overwriting is intentional. |
| Tests pass but `uv build` fails | Check access to the setuptools build backend from `pyproject.toml`; do not upload or tag unverified artifacts. |
| An unexpected file appears staged | Unstage *that path* with `git restore --staged PATH`, review `git diff --cached --name-only`, and investigate before committing. |
