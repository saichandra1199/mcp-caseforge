# MCP Caseforge roadmap

This roadmap describes likely next steps for MCP Caseforge. It is a
prioritization guide, **not a promise or a fixed schedule**. Priorities may
change based on maintainer capacity, bug reports, and feedback from developers
who use it with real MCP tool schemas.

## Product direction

Make it easier for developers to create and maintain **reviewable offline
test fixtures** for MCP tool inputs, without repeatedly writing routine cases
by hand.

The core should stay small, deterministic, safe by default, and useful without
an MCP server, an AI service, or network access. Generated fixtures are
candidates for human review—not proof of correct business behavior.

## Shipped

### `0.1.0` — first public release

- Read saved MCP `tools/list` JSON and validate supported JSON Schema
  Draft 2020-12 tool input schemas.
- Generate deterministic candidate fixtures for required values, missing
  required fields, selected invalid values, optional fields, and optional
  field pairs.
- Produce narrowly recognized date-order suggestions labeled `review`.
- Check fixture structure and schema classifications offline.
- Provide a Python API, `mcp-caseforge` CLI, examples, tests, and package
  metadata.
- Publish to TestPyPI and PyPI; verify fresh installs and the CLI; tag `v0.1.0`
  and create a GitHub Release.

## Next priorities

### P0 — Keep the first release understandable and dependable

- [x] Review, commit, and publish the new README, `docs/`, and contributing
  guide to GitHub. The PyPI page for `0.1.0` will continue to show the README
  captured at upload; a documentation-only GitHub commit does not replace an
  already-published PyPI release.
- [ ] Confirm the GitHub Release page for `v0.1.0` is **Published**, not Draft.
- [ ] Decide whether CI should validate the tracked `uv.lock` or continue
  installing directly from `pyproject.toml` with pip; document the choice.
- [ ] Check the existing GitHub Actions run and resolve any failures. The
  workflow is configured to test Python 3.10–3.13 and build/check the package;
  it does not publish releases.
- [ ] Invite early users to try the package with non-sensitive schema
  snapshots and report where setup, generation, or errors are confusing.

**Exit condition:** README, release links, repository status, and configured
CI checks are clear; at least one real user has had a chance to try it. This
does not require collecting private schemas or customer data.

### P1 — Improve feedback and edge-case handling

Prioritize reported friction and correctness gaps before adding broad new
features:

- [ ] Improve error messages for unsupported schemas: identify the tool and
  relevant property/schema path, state the unsupported constraint, and
  suggest a safe next step (for example, add a manual fixture).
- [ ] Add focused tests for boundary and combination cases found in real
  reports, including `additionalProperties`, numeric limits, arrays, nullable
  types, references, and `oneOf`/`anyOf`/`allOf`. Expand only where expected
  behavior can be stated and verified.
- [ ] Document a concise supported-schema matrix and test each claimed
  capability. Keep unsupported features explicit; do not silently fabricate
  a valid example.
- [ ] Review determinism, case IDs, and fixture compatibility. If changing
  fixture output in a way that breaks existing files, document a migration
  path and consider a fixture format version change.
- [ ] Ensure generated candidates stay bounded for large tool listings and
  schemas; add a regression test for any performance issue users report.

**Exit condition:** each new supported behavior has a test, documented
limitations remain accurate, and errors are actionable without exposing
secrets.

### P2 — Add integrations only when they remove repeated work

Consider these only after user feedback demonstrates demand:

- [ ] A small pytest helper or documented fixture pattern for checking many
  saved cases with readable per-case failures.
- [ ] A reusable adapter for importing tool definitions from a commonly used
  MCP SDK, if users repeatedly need the same conversion. Keep saved JSON as
  the baseline interchange format and make any adapter optional.
- [ ] Better selection of optional-field combinations, such as configurable
  pairwise coverage, if users need more coverage and the behavior can remain
  deterministic and bounded.

Before building an integration, check existing MCP and pytest ecosystem
solutions and ask users what they currently do. Prefer a small optional
integration over adding mandatory runtime dependencies to the core.

## Possible `1.0` readiness criteria

Consider `1.0.0` only when the project can make and uphold clear compatibility
promises. At minimum:

- [ ] The public Python API and CLI have been reviewed and documented.
- [ ] Fixture format compatibility and versioning policy are documented.
- [ ] Supported and unsupported schema features are explicit and covered by
  tests.
- [ ] The package has meaningful use and feedback beyond the sample schemas.
- [ ] Installation, supported Python versions, CI, and release instructions
  are verified.
- [ ] Safety language still makes clear that schema validity is not business
  correctness and generated arguments are not automatically executed.

There is no target date for `1.0`; release it when these criteria are met, not
just because a certain amount of time has passed.

## Non-goals unless the project direction changes

- Automatically connecting to or invoking live MCP tools.
- Treating generated inputs as safe to execute or as complete integration
  tests.
- Claiming comprehensive support for arbitrary JSON Schema synthesis.
- General natural-language understanding of tool descriptions.
- Making an LLM or hosted service mandatory for generation.
- Adding large framework dependencies to solve a narrowly scoped problem.

These limits reduce risk and keep the package useful in offline development
and CI. Revisit a non-goal only with a clear user need, an opt-in design, and
appropriate safety and maintenance plans.

## How to propose or reprioritize work

Open a GitHub issue with:

1. The repetitive task you want to reduce and how you do it today.
2. A minimal, anonymized tool schema or fixture that demonstrates the need.
   Do not include API keys, customer information, or private production
   schemas.
3. What result you expect and how you would verify it.
4. Any existing package or workflow you tried.

Bug reports should include the Caseforge version, Python version, a minimal
sanitized input, and the exact error/output. The project may ask for more
information before treating an idea as a committed roadmap item.
