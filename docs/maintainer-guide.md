# Maintainer guide for MCP Caseforge

This is a practical checklist for maintaining
[`saichandra1199/mcp-caseforge`](https://github.com/saichandra1199/mcp-caseforge).
It is tailored to a small, single-maintainer Python package. You do **not**
need to complete everything before inviting contributors. Start with the
“Do these first” checklist, then add process as the project grows.

## Current project snapshot

Current known project state (December 31, 2026):

- The package is on PyPI and has a `v0.1.0` GitHub tag/release.
- `main` contains public user, beginner, development, and maintainer guides
  under `docs/`; the user's `central.md` is local-only.
- CI is configured to test and build the package on a Python-version matrix;
  the user confirmed that Actions run `52978183893` for commit `04ffb32`
  succeeded. Check GitHub for any newer run before relying on this.
- `CONTRIBUTING.md` exists, but GitHub issue/PR templates and `SECURITY.md`
  may still be useful additions.
- `uv.lock` is tracked at `04ffb32`; the current CI installs dependencies
  using pip from `pyproject.toml` and does not consume the lockfile.

Repository security settings, issue status, release Published/Draft state,
and any CI run later than `52978183893` are not verified here. Check GitHub
directly rather than inferring those states from the docs or old screenshots.

## Your first independent maintenance pass

This is the order to follow when returning to the project after a break.
It avoids accidentally mixing a documentation change with a package release:

1. From the local repo root, run `git status --short --branch`. Identify
   already-modified/untracked work **before** starting a new issue.
   If `uv.lock` changes, review its dependency diff; the current CI does not
   validate the tracked lockfile.
2. Read the [roadmap](roadmap.md), new issues, PRs, and the Actions page.
   Check the actual run for the branch you plan to merge; a configured
   workflow is not evidence it passed.
3. Respond first to vulnerability reports and broken published behavior,
   then to scoped contributor questions. Ask for sanitized reproduction
   data, not production schemas or tokens.
4. For each proposed change: pick the responsible module with the
   [architecture tour](architecture.md); check tests/docs and review the
   staged diff using [development](development.md). Merge only when the
   intended checks pass and the diff contains no private files.
5. Release **only** for an intentional new version with the separate
   [release maintenance](#release-maintenance) checklist. Documentation
   changes pushed to GitHub alone do not rewrite an older PyPI release.

Keep a small note of which checks you *actually* completed and which
GitHub settings still need verification. A solo maintainer does not need
to add every template or automation feature at once.

## Do these first

### 1. Check the repository landing page

On the repository page, make sure:

- The description says what Caseforge does in one sentence.
- The website/homepage points to the repository or PyPI page.
- Issues and pull requests are enabled.
- Useful topics are set, for example `python`, `mcp`, `testing`,
  `json-schema`, and `developer-tools`. Choose only topics that accurately
  describe the project.
- README installation instructions and the release link are correct.
- `v0.1.0` appears as a **published** GitHub Release, not a draft.

GitHub topics help people discover related projects; keep them specific and
accurate. See [GitHub's topic guide](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics).

### 2. Verify CI on the latest commit

Open **Actions** in GitHub and confirm the workflow passed on the documentation
commit. The current workflow tests Python 3.10–3.13, runs the example test,
builds distributions, and checks them with Twine. It does **not** publish to
PyPI.

If a run fails:

1. Open the failed job and identify the failing Python version and command.
2. Reproduce locally where possible.
3. Fix the cause or update the workflow if the failure is an infrastructure
   issue.
4. Rerun CI and confirm green before treating the commit as verified.

At a regular maintenance interval, check whether the supported Python range
and CI matrix still match the project's claims. Add newly supported Python
versions after testing them; remove old versions only after deciding and
documenting the support policy.

### 3. Choose what to do with `uv.lock`

`uv.lock` is tracked. It does not affect users installing `mcp-caseforge`
from PyPI; it records resolved dependencies for uv-managed development. The
current GitHub Actions workflow installs from `pyproject.toml` using pip and
does not use this lockfile.

Current options:

- **Keep it tracked.** Update intentionally when project dependency metadata
  changes; consider a uv-based CI validation if maintainers want CI to check
  it.
- **Stop tracking it only by an explicit project decision.** Document that
  decision and adjust contributor instructions instead of deleting a local
  file accidentally.

Do not regenerate or change the lockfile without reviewing the dependency
diff. See uv's
[project and lockfile documentation](https://docs.astral.sh/uv/concepts/projects/).

### 4. Make the first contributor tasks easy to find

Create a small, useful set of labels in **Issues → Labels**, such as:

- `bug`
- `enhancement`
- `documentation`
- `good first issue`
- `help wanted`

Use `good first issue` only for tasks with a clear scope, a likely solution,
and enough instructions that a newcomer can make progress. Add a test or
acceptance criteria where appropriate. Do not label speculative or blocked
work as beginner-friendly.

Before creating issues, check for duplicates. Prefer a few specific tasks
derived from real friction or the roadmap over a large backlog of invented
features. The [roadmap](roadmap.md) is a starting point, not a commitment.
GitHub supports issue forms and templates to help contributors provide useful
details; see [GitHub issue templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/configuring-issue-templates-for-your-repository).

## Contributor onboarding

`CONTRIBUTING.md` already provides the basic contribution path. As maintainers,
keep it accurate and make it easy to find:

- Link it from the README (already linked) and ensure GitHub displays it in
  the repository's contribution guidance.
- Add a short **bug report** issue form that asks for the package version,
  Python version, command, sanitized input, expected result, and actual
  result.
- Add a separate **feature request** form asking what repetitive work the
  feature would remove, how the user solves it now, and how it could be
  verified.
- Add a pull request template with a short summary, tests run, documentation
  impact, and any fixture/API compatibility notes.
- Consider a Code of Conduct if you are ready to maintain and enforce one.
  Adopt a recognized text and provide a contact route you are willing to
  monitor; do not add one as decoration.

Issue templates and PR templates reduce back-and-forth, but keep them short:
contributors should not need to fill out a long form to report a small bug.
See GitHub's guides for [healthy contributions](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions)
and [pull request templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository).

## Issue triage: a simple routine

You do not need to promise immediate support. Set a realistic expectation in
the README or repository description if response times are limited.

When a new issue arrives:

1. Thank the reporter and check for duplicates.
2. Ask for missing details; request sanitized examples only.
3. Reproduce bugs using a minimal local schema/fixture when possible.
4. Add a label and milestone only when they clarify priority or scope.
5. Decide whether it is a bug, a user-documentation gap, a feature request,
   or out of scope. Explain the decision politely.
6. For accepted work, write observable acceptance criteria and mention
   relevant tests/docs.
7. Close resolved issues with the fixing PR or release when practical.

For this project, keep the safety boundary explicit: schema validity is not
business correctness, and generated arguments are never automatically sent
to a live tool. Do not ask reporters to upload production schemas or
customer data.

## Review pull requests consistently

Use this lightweight checklist:

- [ ] Does the change solve a documented user problem?
- [ ] Are tests added or updated, and do they pass?
- [ ] Does every generated valid/invalid classification get checked against
      the schema?
- [ ] Is generation still deterministic and bounded?
- [ ] Does the change preserve offline behavior and avoid executing tools?
- [ ] Are errors actionable without including secrets or full sensitive
      values?
- [ ] Are CLI/API/fixture-format changes documented?
- [ ] Do README, guides, roadmap, and tests agree with actual behavior?
- [ ] Is the diff focused and free of credentials, local config, build output,
      or private notes?

For changes to public Python APIs or fixture format, think about compatibility
and migration before merging. A feature request is not automatically a reason
to add a mandatory dependency; prefer the smallest optional integration that
solves the repeated task.

## Protect `main` without blocking a solo maintainer

Consider a GitHub ruleset or branch protection rule for `main`:

- Block force pushes and branch deletion.
- Require the existing test/build status checks before merging a pull request.
- Encourage all external contributions to arrive through pull requests.
- Do **not** require an approving review if you are the only reviewer; that
  can leave you unable to merge your own changes. Add review requirements
  when another trusted maintainer can review, or configure an appropriate
  administrator bypass.

Test the rule with your actual workflow so you do not accidentally block
urgent fixes. GitHub documents [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
and [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository).

## Security and dependencies

### Set up a private vulnerability-reporting path

Add a root-level `SECURITY.md` that tells users how to report a vulnerability
privately and which released versions are supported. Then, in
**Settings → Security & analysis**, enable GitHub's private vulnerability
reporting if available for the repository. Do not direct security reports to
public issues.

GitHub can provide a private reporting channel for public repositories when
it is enabled. See [security policy guidance](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/add-security-policy)
and [private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository).

### Turn on dependency monitoring

In **Settings → Security & analysis**, review dependency graph and Dependabot
security alerts. Consider a `.github/dependabot.yml` for weekly updates to:

- Python package dependencies (`pip` ecosystem; review lockfile/configuration
  choices before enabling).
- GitHub Actions used by `.github/workflows/`.

Review and test Dependabot pull requests; do not enable blind automatic
merging. Keep runtime dependencies small and update them deliberately.
See GitHub's [Dependabot version update setup](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/configure-version-updates).

### Protect credentials

- Never commit PyPI tokens, GitHub tokens, passwords, `.env` files, or
  customer schemas.
- If a credential is exposed, revoke it immediately, issue a replacement,
  and assess where it was copied. Deleting it from the latest commit is not
  enough if it was pushed.
- Use least privilege for repository/workflow tokens.
- Prefer PyPI Trusted Publishing over a long-lived upload token in CI once
  you are ready to automate publishing.

## Release maintenance

The current workflow checks code and builds artifacts but does not publish.
For every future release:

1. Choose a version that has **never been uploaded** for this project.
2. Update version and release notes/changelog; run the full test suite.
3. Build wheel and source distribution; run `twine check`.
4. Inspect artifact contents for missing code, wrong metadata, or private
   files.
5. Test the exact version from TestPyPI in a clean environment.
6. Upload the same verified artifacts to production PyPI.
7. Install from production PyPI in a fresh environment and smoke-test the
   import and CLI.
8. Create and push an annotated Git tag matching the package version, then
   publish the matching GitHub Release.
9. Confirm CI, PyPI files, Git tag, and GitHub Release all refer to the
   intended source/version.

Never try to replace files already uploaded under an existing PyPI version.
Fixes require a new version and rebuilt files. For the project-specific
development and build commands, see [development](development.md); for
publishing security and authentication, follow the official PyPI guidance
linked below.

### Move from manual uploads to Trusted Publishing

When manual releases become error-prone, configure a PyPI Trusted Publisher
for this repository and a dedicated GitHub Actions release workflow.
Trusted Publishing uses short-lived OIDC credentials instead of storing a
long-lived PyPI API token in GitHub. Restrict the publisher to the intended
repository and workflow/environment, grant only the required workflow
permissions, and test the configuration before relying on it.

Do not add a publishing workflow that triggers on every push. Publish only
from deliberate release events/tags after tests and artifact checks pass.
Follow current [PyPI Trusted Publisher setup](https://docs.pypi.org/trusted-publishers/)
and [GitHub Actions publishing instructions](https://docs.pypi.org/trusted-publishers/using-a-publisher/).

## Project health over time

### Weekly or when activity arrives

- Review new issues, pull requests, and security notifications.
- Acknowledge useful reports even if you cannot fix them immediately.
- Keep labels and milestones meaningful; close duplicates with a link.

### Before each release

- Confirm supported Python versions and runtime dependencies.
- Run tests, package build/check, and clean-environment install tests.
- Review changelog/release notes and update README or guides as needed.
- Inspect the sdist and wheel; verify no private files are included.
- Verify the release tag points to the intended commit.

### Occasionally

- Review unresolved issues and roadmap priorities; close or defer stale items
  with an explanation rather than silently letting expectations accumulate.
- Check GitHub Actions runs, dependency alerts, repository access, and PyPI
  publishing configuration.
- Try the beginner installation path from a clean environment.
- Ask users what task remains repetitive before adding integrations or
  increasing scope.
- Consider a second trusted maintainer only when there is sustained activity
  and the person understands the project's safety and release practices.

Do not set a support SLA that you cannot sustain. Consistent, honest
communication is more useful than promising rapid answers.

## Suggested order for this repository

1. Verify the latest GitHub Actions workflow is green and the `v0.1.0`
   release is published.
2. Decide whether CI should validate tracked `uv.lock` (the current workflow
   does not use it).
3. Add short issue forms and a PR template; create only a few clear
   contributor tasks.
4. Add `SECURITY.md` and enable private vulnerability reporting.
5. Enable dependency alerts and configure reviewed Dependabot updates for
   Python dependencies and GitHub Actions.
6. Add a small changelog/release-note habit before the next release.
7. Configure PyPI Trusted Publishing when ready to automate; keep manual
   publishing until the workflow is tested.

## Official references

- GitHub: [healthy contributions](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions)
- GitHub: [issue and pull request templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests)
- GitHub: [branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- GitHub: [security policy](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/add-security-policy)
- GitHub: [Dependabot version updates](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/configure-version-updates)
- PyPI: [Trusted Publishing overview](https://docs.pypi.org/trusted-publishers/)
- uv: [projects and lockfiles](https://docs.astral.sh/uv/concepts/projects/)
