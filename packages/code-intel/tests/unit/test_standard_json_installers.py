"""Public install and uninstall behavior for top-level mcpServers files."""
import json
from pathlib import Path

import pytest
from attocode_intel import installer


@pytest.mark.parametrize(("target", "path", "user_dir"), [
    ("cursor", ".cursor/mcp.json", False),
    ("windsurf", ".windsurf/mcp.json", False),
    ("vscode", ".vscode/mcp.json", False),
    ("roo-code", ".roo/mcp.json", False),
    ("trae", ".trae/mcp.json", False),
    ("kiro", ".kiro/settings/mcp.json", False),
    ("firebase", ".idx/mcp.json", False),
    ("continue", ".continue/mcp.json", False),
    ("gemini-cli", ".gemini/settings.json", True),
    ("junie", ".junie/mcp/mcp.json", True),
    ("amazon-q", ".aws/amazonq/mcp.json", True),
    ("copilot-cli", ".copilot/mcp-config.json", True),
    ("cline", "desktop/cline_mcp_settings.json", True),
    ("claude-desktop", "desktop/claude_desktop_config.json", True),
])
def test_standard_config_lifecycle(tmp_path, monkeypatch, target, path, user_dir):
    home = tmp_path / "home"
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.setattr(Path, "home", lambda: home)
    monkeypatch.setattr(installer, "_get_user_config_dir", lambda _: home / "desktop")
    monkeypatch.setattr(installer, "_find_command", lambda _: "attocode-code-intel")
    config = (home if user_dir else project) / path
    assert installer.uninstall(target, str(project), scope="user")
    assert not config.exists()
    assert installer.install(target, str(project), scope="user")
    first = config.read_bytes()
    assert installer.install(target, str(project), scope="user")
    assert config.read_bytes() == first
    original = {"theme": "dark", "mcpServers": {"other": {"command": "other"}}}
    config.write_text(json.dumps(original))
    assert installer.install(target, str(project), scope="user")
    assert installer.uninstall(target, str(project), scope="user")
    assert json.loads(config.read_text()) == original
    config.write_text("{invalid")
    assert installer.uninstall(target, str(project), scope="user")
    assert config.read_text() == "{invalid"
    assert installer.install(target, str(project), scope="user")
    assert "attocode-code-intel" in json.loads(config.read_text())["mcpServers"]


@pytest.mark.parametrize(("target", "file", "include_project"), [
    ("amazon-q", ".aws/amazonq/mcp.json", False),
    ("copilot-cli", ".copilot/mcp-config.json", False),
    ("gemini-cli", ".gemini/settings.json", True),
    ("junie", ".junie/mcp/mcp.json", True),
])
def test_default_project_argument(tmp_path, monkeypatch, target, file, include_project):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(installer, "_find_command", lambda _: "attocode-code-intel")
    assert installer.install(target, scope="user")
    args = json.loads((tmp_path / file).read_text())["mcpServers"]["attocode-code-intel"]["args"]
    assert args == (["--local-only", "--project", str(tmp_path)] if include_project else ["--local-only"])


@pytest.mark.parametrize(("content", "error"), [
    ("[]", AttributeError),
    ('{"mcpServers":null}', TypeError),
    ('{"mcpServers":["attocode-code-intel"]}', TypeError),
])
def test_invalid_structure_preserves_file(tmp_path, monkeypatch, content, error):
    monkeypatch.setattr(installer, "_find_command", lambda _: "attocode-code-intel")
    path = tmp_path / ".cursor" / "mcp.json"
    path.parent.mkdir()
    path.write_text(content)
    for operation in (installer.install, installer.uninstall):
        with pytest.raises(error):
            operation("cursor", str(tmp_path))
        assert path.read_text() == content
