"""Install and remove entries in client configs with a top-level mcpServers object."""
from __future__ import annotations

import json
import sys
from collections.abc import Container
from pathlib import Path
from typing import NamedTuple, Protocol, assert_never

SERVER = "attocode-code-intel"
EDITOR_DIRS = {
    "cursor": ".cursor", "windsurf": ".windsurf", "vscode": ".vscode", "roo-code": ".roo",
    "trae": ".trae", "kiro": ".kiro/settings", "firebase": ".idx", "continue": ".continue",
}


class ProjectEditor(NamedTuple):
    name: str


class ScopedClient(NamedTuple):
    path: str
    scope: str


class UserClient(NamedTuple):
    path: Path | None


Destination = ProjectEditor | ScopedClient | UserClient


class BuildEntry(Protocol):
    def __call__(self, project_dir: str | None, *, vscode_cursor_stdio: bool) -> dict[str, object]: ...


def config_path(destination: Destination, project: str) -> Path | None:
    if isinstance(destination, ProjectEditor):
        directory = EDITOR_DIRS.get(destination.name)
        if directory is None:
            print(f"Error: Unknown target '{destination.name}'", file=sys.stderr)
            return None
        return Path(project) / directory / "mcp.json"
    if isinstance(destination, ScopedClient):
        root = Path.home() if destination.scope == "user" else Path(project)
        return root / destination.path
    if isinstance(destination, UserClient):
        return destination.path
    assert_never(destination)


def _read(path: Path) -> dict[str, object]:
    data: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise AttributeError(f"Expected a JSON object in {path}")
    return data


def _write(path: Path, config: dict[str, object]) -> None:
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def install(destination: Destination, project: str, build: BuildEntry) -> bool:
    path = config_path(destination, project)
    if path is None:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        config = _read(path)
    except FileNotFoundError:
        config = {}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        print(f"Cannot read {path} as UTF-8 JSON. Check the file format and read permissions.", file=sys.stderr)
        return False
    servers = config.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        raise TypeError("mcpServers must be a JSON object")
    argument = None if isinstance(destination, UserClient) and project == "." else project
    servers[SERVER] = build(argument, vscode_cursor_stdio=isinstance(destination, ProjectEditor))
    _write(path, config)
    print(f"Installed {SERVER} into {path}")
    return True


def uninstall(destination: Destination, project: str = ".") -> bool:
    path = config_path(destination, project)
    if path is None:
        return False
    if not path.exists():
        print(f"No config found at {path}")
        return True
    try:
        config = _read(path)
    except (OSError, json.JSONDecodeError):
        return True
    servers = config.get("mcpServers", {})
    if not isinstance(servers, Container):
        raise TypeError("mcpServers must be a JSON object")
    if SERVER in servers:
        if not isinstance(servers, dict):
            raise TypeError("mcpServers must be a JSON object")
        del servers[SERVER]
        _write(path, config)
        print(f"Removed {SERVER} from {path}")
    return True
