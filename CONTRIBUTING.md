# Contributing to MCP Caseforge

Thank you for helping make offline MCP tool tests less repetitive.

## Report a bug or suggest an improvement

Search existing GitHub issues first. In a new issue, explain what task you
were trying to perform, what you expected, and what happened instead.
If possible, include:

- Caseforge and Python versions.
- A **minimal, anonymized** tool listing or fixture that reproduces the
  behavior.
- The command you ran and its error/output (with credentials removed).
- Whether this is a correctness bug, confusing documentation, or a feature
  you would use repeatedly.

Please do **not** publish tokens, customer data, or confidential tool
descriptions. If unsure, describe the schema rather than attaching it.

## Submit a change

1. Discuss larger features in an issue before building them; see the
   [roadmap](docs/roadmap.md) for current priorities and non-goals.
2. Fork and clone the repository, then make a focused branch.
3. Follow [development setup and checks](docs/development.md).
4. Add or update tests and relevant documentation for behavior changes.
5. Open a pull request explaining the problem, the change, and how you
   verified it. Note any changes to the CLI or fixture format.

Do not include local credentials, generated secrets, virtual environments,
or private notes in a pull request. Caseforge does not call servers or AI
models; proposals to introduce live execution need a separate safety and
design discussion.
