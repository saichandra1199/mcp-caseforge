import json
import os
import subprocess
import sys

import pytest

from mcp_caseforge import CaseforgeError, load_tools


def run_cli(*args):
    env = os.environ.copy()
    env["PYTHONPATH"] = "src"
    return subprocess.run(
        [sys.executable, "-m", "mcp_caseforge", *map(str, args)],
        capture_output=True, text=True, env=env, check=False,
    )


def test_generate_check_and_no_overwrite(tmp_path):
    destination = tmp_path / "fixtures.json"
    result = run_cli("generate", "examples/tools.json", "--output", destination)
    assert result.returncode == 0, result.stderr
    cases = json.loads(destination.read_text())["cases"]
    assert any(case["expected"] == "review" for case in cases)
    assert run_cli("check", "examples/tools.json", destination).returncode == 0
    result = run_cli("generate", "examples/tools.json", "--output", destination)
    assert result.returncode == 2
    assert "exists" in result.stderr
    assert run_cli(
        "generate", "examples/tools.json", "--output", destination, "--force"
    ).returncode == 0


def test_rejects_bad_snapshot_and_remote_ref(tmp_path):
    source = tmp_path / "tools.json"
    source.write_text(json.dumps({
        "tools": [{"name": "bad", "inputSchema": {
            "type": "object", "properties": {
                "x": {"$ref": "https://example.com/schema.json"}
            }
        }}]
    }))
    with pytest.raises(CaseforgeError, match="only local"):
        load_tools(source)
    assert run_cli("generate", source, "--output", tmp_path / "out.json").returncode == 2
    assert not (tmp_path / "out.json").exists()


def test_rejects_wrong_format(tmp_path):
    source = tmp_path / "tools.json"
    source.write_text(json.dumps({"tools": [{"name": "x", "inputSchema": []}]}))
    with pytest.raises(CaseforgeError, match="inputSchema"):
        load_tools(source)
