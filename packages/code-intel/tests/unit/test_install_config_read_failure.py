"""Verify that the installer preserves a client config it cannot read."""
import json
import subprocess
import sys

import pytest
from attocode_intel import _standard_json, installer


def install_cursor(project):
    return subprocess.run(
        [sys.executable, "-m", "attocode_intel.entrypoint", "install", "cursor", "--project", str(project)],
        capture_output=True, text=True, timeout=30,
    )


@pytest.mark.parametrize("original", [
    b'{"client_setting": "fixture-only-setting",',
    b'{"client_setting": "fixture-only-setting\xff"}',
], ids=["invalid-json", "invalid-utf8"])
def test_cli_refuses_invalid_text(tmp_path, original, record_property):
    config = tmp_path / ".cursor" / "mcp.json"
    config.parent.mkdir()
    config.write_bytes(original)
    result = install_cursor(tmp_path)
    preserved = config.read_bytes() == original
    record_property("bytes_preserved", str(preserved).lower())
    record_property("exit_code", str(result.returncode))
    assert preserved and result.returncode == 1 and str(config) in result.stderr and "Traceback" not in result.stderr, (
        "REGRESSION: install fails to refuse invalid client JSON cleanly"
    )
    assert "fixture-only-setting" not in result.stderr
    assert "Installed" not in result.stdout


def test_install_refuses_read_error(tmp_path, monkeypatch, capsys, record_property):
    config = tmp_path / ".cursor" / "mcp.json"
    config.parent.mkdir()
    original = b'{"client_setting": "preserve"}\n'
    config.write_bytes(original)

    def deny_read(path):
        assert path == config
        raise PermissionError("test read refusal")

    monkeypatch.setattr(_standard_json, "_read", deny_read)
    installed = installer.install("cursor", str(tmp_path))
    preserved = config.read_bytes() == original
    record_property("bytes_preserved", str(preserved).lower())
    assert not installed and preserved, "REGRESSION: install overwrites a client file after a read error"
    assert str(config) in capsys.readouterr().err


def test_cli_preserves_valid_utf8_settings(tmp_path):
    config = tmp_path / ".cursor" / "mcp.json"
    config.parent.mkdir()
    config.write_text('{"label": "café", "mcpServers": {"other": {"command": "other"}}}', encoding="utf-8")
    result = install_cursor(tmp_path)
    assert result.returncode == 0, result.stderr
    data = json.loads(config.read_text(encoding="utf-8"))
    assert data["label"] == "café"
    assert data["mcpServers"]["other"] == {"command": "other"}
    assert "attocode-code-intel" in data["mcpServers"]
