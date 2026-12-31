# Python API and offline pytest

Install `mcp-caseforge` into the **same environment** where you run this
Python code (for example, `uv add mcp-caseforge` in an uv project or
`python -m pip install mcp-caseforge` in an active environment). The import
name uses an underscore: `mcp_caseforge`.

## Load, generate, save, and check

```python
from mcp_caseforge import (
    check_cases,
    generate_cases,
    load_fixture,
    load_tools,
    save_fixture,
)

tools = load_tools("tools.json")
cases = generate_cases(tools, max_cases=20)
save_fixture("cases.json", cases)  # Refuses to overwrite by default.

fixture = load_fixture("cases.json")
assert check_cases(tools, fixture) == len(fixture["cases"])
```

`load_tools` reads a saved `tools/list` JSON file. `generate_cases` also
accepts a Python list of tool dictionaries or a dictionary with a `tools`
array. `save_fixture(..., force=True)` can overwrite an existing file if you
explicitly opt in. `check_cases` returns the number of checked cases; errors
raise `CaseforgeError`.

> **What this checks:** only fixture shape and each case's classification
> against JSON Schema. No server is contacted; no tool is executed.

## Pytest: readable per-case failures

After reviewing and saving `cases.json`, you can test its schema
classifications one case at a time:

```python
import pytest

from mcp_caseforge import check_cases, load_fixture, load_tools

TOOLS = load_tools("tools.json")
CASES = load_fixture("cases.json")["cases"]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["id"])
def test_case_still_matches_schema(case):
    single_case = {"format_version": 1, "cases": [case]}
    assert check_cases(TOOLS, single_case) == 1
```

The repository includes a working example at
[`examples/test_tool_schemas.py`](../examples/test_tool_schemas.py).
It performs **offline checks only**.

To test actual MCP runtime behavior, you would need your *own* MCP client,
controlled test server, explicit expected responses, and safeguards against
side effects. Do not run automatically generated arguments against
production tools.

See [CLI and fixtures](cli-and-fixtures.md) for fixture fields and
[scope and safety](scope-and-safety.md) for limitations.
