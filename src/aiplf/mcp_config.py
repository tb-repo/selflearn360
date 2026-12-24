"""Install SelfLearn360 MCP server entries into native local client configs."""
from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Iterable

SERVER_NAME = "selflearn360"
CLIENT_CONFIGS = {
    "claude": ".mcp.json",
    "cursor": ".cursor/mcp.json",
    "gemini": ".gemini/settings.json",
    "copilot": ".mcp.json",
    "kiro": ".kiro/settings/mcp.json",
    "codex": ".codex/config.toml",
}


def _server_entry(python_executable: str, workspace: Path, client: str) -> dict:
    entry = {
        "command": python_executable,
        "args": ["-m", "aiplf.mcp_server"],
        "env": {"AIPLF_WORKSPACE": str(workspace)},
    }
    if client == "copilot":
        entry["type"] = "stdio"
    return entry


def _write_json_config(path: Path, entry: dict, force: bool) -> bool:
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError(f"Cannot safely update invalid JSON config: {path}") from exc
        if not isinstance(data, dict):
            raise ValueError(f"Expected a JSON object at the root of {path}")
    else:
        data = {}

    servers = data.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        raise ValueError(f"Expected 'mcpServers' to be an object in {path}")
    existing = servers.get(SERVER_NAME)
    if existing == entry:
        return False
    if existing is not None and not force:
        raise ValueError(
            f"{path} already defines '{SERVER_NAME}' differently. "
            "Review it or rerun with --force to replace only that server entry."
        )
    servers[SERVER_NAME] = entry
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def _toml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _write_codex_config(path: Path, entry: dict, force: bool) -> bool:
    existing_text = path.read_text(encoding="utf-8") if path.exists() else ""
    try:
        current = tomllib.loads(existing_text) if existing_text.strip() else {}
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"Cannot safely update invalid TOML config: {path}") from exc

    servers = current.get("mcp_servers", {})
    if not isinstance(servers, dict):
        raise ValueError(f"Expected 'mcp_servers' to be a TOML table in {path}")
    existing = servers.get(SERVER_NAME)
    expected = {
        "command": entry["command"],
        "args": entry["args"],
        "env": entry["env"],
    }
    if existing == expected:
        return False
    if existing is not None:
        if not force:
            raise ValueError(
                f"{path} already defines '{SERVER_NAME}' differently. "
                "Review it or rerun with --force to replace only that server entry."
            )
        # Remove the server table and any nested tables, stopping at the next
        # unrelated table. Other MCP server entries remain untouched.
        pattern = re.compile(
            r"(?ms)^\[mcp_servers\.selflearn360\](?:\s*.*?)(?=^\[(?!mcp_servers\.selflearn360(?:\.|\]))|\Z)"
        )
        updated, count = pattern.subn("", existing_text)
        if count == 0:
            raise ValueError(
                f"Cannot safely replace the existing Codex entry in {path}; edit it manually."
            )
        existing_text = updated.rstrip() + "\n\n"

    block = (
        f"[mcp_servers.{SERVER_NAME}]\n"
        f"command = {_toml_string(entry['command'])}\n"
        f"args = [\"-m\", \"aiplf.mcp_server\"]\n\n"
        f"[mcp_servers.{SERVER_NAME}.env]\n"
        f"AIPLF_WORKSPACE = {_toml_string(entry['env']['AIPLF_WORKSPACE'])}\n"
    )
    candidate = existing_text.rstrip() + ("\n\n" if existing_text.strip() else "") + block
    try:
        parsed = tomllib.loads(candidate)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(
            f"Could not safely merge the SelfLearn360 server into {path}; "
            "existing Codex configuration was left unchanged."
        ) from exc
    if parsed.get("mcp_servers", {}).get(SERVER_NAME) != expected:
        raise ValueError(f"Codex configuration validation failed for {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(candidate, encoding="utf-8")
    return True


def install_mcp_configs(
    target: Path,
    clients: Iterable[str] = ("all",),
    *,
    python_executable: str | None = None,
    workspace: Path | None = None,
    force: bool = False,
) -> list[Path]:
    """Merge SelfLearn360's stdio server into selected project-scoped client configs.

    Existing unrelated configuration is retained. Conflicting SelfLearn360 entries
    require --force. Learner records default to a gitignored project-local directory.
    """
    selected = set(clients)
    if "all" in selected:
        selected = set(CLIENT_CONFIGS)
    unknown = selected - set(CLIENT_CONFIGS)
    if unknown:
        raise ValueError(f"Unknown MCP client(s): {', '.join(sorted(unknown))}")
    if not selected:
        raise ValueError("Select at least one MCP client.")

    root = target.expanduser().resolve()
    data_root = (workspace or (root / ".selflearn360" / "subjects")).expanduser().resolve()
    raw_executable = python_executable or sys.executable
    expanded_executable = Path(raw_executable).expanduser()
    executable = str(expanded_executable.resolve()) if expanded_executable.is_absolute() else raw_executable
    written: list[Path] = []

    # Claude Code and Copilot intentionally share the portable workspace-root
    # .mcp.json format; process the path once and use the Copilot-compatible entry.
    paths = sorted({CLIENT_CONFIGS[name] for name in selected})
    for relative in paths:
        path = root / relative
        client = "copilot" if relative == ".mcp.json" and "copilot" in selected else next(
            name for name in selected if CLIENT_CONFIGS[name] == relative
        )
        entry = _server_entry(executable, data_root, client)
        changed = (
            _write_codex_config(path, entry, force)
            if client == "codex"
            else _write_json_config(path, entry, force)
        )
        if changed:
            written.append(path)

    gitignore = root / ".gitignore"
    current = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""
    if ".selflearn360/" not in {line.strip() for line in current.splitlines()}:
        gitignore.parent.mkdir(parents=True, exist_ok=True)
        gitignore.write_text(current.rstrip() + ("\n" if current.strip() else "") + ".selflearn360/\n", encoding="utf-8")
        written.append(gitignore)
    return written
