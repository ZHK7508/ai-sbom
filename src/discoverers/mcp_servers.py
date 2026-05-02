"""Discover MCP servers from config files."""

import json
from pathlib import Path
from src.models import Component, Trust

_OFFICIAL_PREFIX = "@modelcontextprotocol/"
_CONFIG_FILES = ["claude_desktop_config.json", "mcp.json", "mcp_servers.json"]


def _trust(args: list[str]) -> Trust:
    for arg in args:
        if _OFFICIAL_PREFIX in arg:
            return "vendor"
    return "community"


def run(project_path: Path) -> list[Component]:
    components: list[Component] = []
    for cfg_name in _CONFIG_FILES:
        cfg = project_path / cfg_name
        if not cfg.exists():
            continue
        try:
            data = json.loads(cfg.read_text())
            servers = data.get("mcpServers", data.get("servers", {}))
            for name, conf in servers.items():
                args = conf.get("args", [])
                trust = _trust(args)
                pkg = next((a for a in args if a.startswith("@") or (a and a[0].isalpha() and "/" not in a and not a.startswith("-"))), name)
                components.append(Component(
                    name=pkg,
                    kind="mcp-server",
                    trust=trust,
                    properties={"server_name": name, "command": conf.get("command", "")},
                ))
        except Exception:
            pass
    return components
