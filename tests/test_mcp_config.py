from pathlib import Path
import json
import sys
import tomllib

import pytest

from aiplf.mcp_config import install_mcp_configs


def test_install_all_clients_merges_native_configs_and_ignores_learner_data(tmp_path: Path):
    (tmp_path / ".mcp.json").write_text(
        json.dumps({"mcpServers": {"existing": {"command": "existing"}}}),
        encoding="utf-8",
    )
    written = install_mcp_configs(tmp_path, ["all"])

    shared = json.loads((tmp_path / ".mcp.json").read_text(encoding="utf-8"))
    assert set(shared["mcpServers"]) == {"existing", "selflearn360"}
    assert shared["mcpServers"]["selflearn360"]["args"] == ["-m", "aiplf.mcp_server"]
    assert shared["mcpServers"]["selflearn360"]["env"]["AIPLF_WORKSPACE"] == str(
        (tmp_path / ".selflearn360" / "subjects").resolve()
    )
    assert (tmp_path / ".cursor/mcp.json").exists()
    assert (tmp_path / ".gemini/settings.json").exists()
    assert (tmp_path / ".kiro/settings/mcp.json").exists()
    codex = tomllib.loads((tmp_path / ".codex/config.toml").read_text(encoding="utf-8"))
    assert codex["mcp_servers"]["selflearn360"]["args"] == ["-m", "aiplf.mcp_server"]
    assert ".selflearn360/" in (tmp_path / ".gitignore").read_text(encoding="utf-8")
    assert len(written) == 6


def test_install_is_idempotent(tmp_path: Path):
    first = install_mcp_configs(tmp_path, ["cursor"])
    second = install_mcp_configs(tmp_path, ["cursor"])
    assert len(first) == 2
    assert second == []


def test_existing_server_is_preserved_without_force(tmp_path: Path):
    path = tmp_path / ".cursor/mcp.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"mcpServers": {"selflearn360": {"command": "custom"}}}))
    with pytest.raises(ValueError, match="already defines"):
        install_mcp_configs(tmp_path, ["cursor"])
    assert json.loads(path.read_text())["mcpServers"]["selflearn360"]["command"] == "custom"


def test_force_replaces_only_selflearn360_entry(tmp_path: Path):
    path = tmp_path / ".cursor/mcp.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "other": {"keep": True},
        "mcpServers": {"selflearn360": {"command": "old"}, "other-server": {"command": "keep"}},
    }))
    install_mcp_configs(tmp_path, ["cursor"], force=True)
    result = json.loads(path.read_text())
    assert result["other"] == {"keep": True}
    assert result["mcpServers"]["other-server"] == {"command": "keep"}
    assert result["mcpServers"]["selflearn360"]["command"] == str(Path(sys.executable).resolve())


def test_invalid_json_is_not_overwritten(tmp_path: Path):
    path = tmp_path / ".gemini/settings.json"
    path.parent.mkdir(parents=True)
    path.write_text("{ invalid")
    with pytest.raises(ValueError, match="invalid JSON"):
        install_mcp_configs(tmp_path, ["gemini"])
    assert path.read_text() == "{ invalid"


def test_codex_existing_config_is_merged_and_validated(tmp_path: Path):
    path = tmp_path / ".codex/config.toml"
    path.parent.mkdir(parents=True)
    path.write_text('[model]\nname = "example"\n')
    install_mcp_configs(tmp_path, ["codex"])
    config = tomllib.loads(path.read_text())
    assert config["model"]["name"] == "example"
    assert config["mcp_servers"]["selflearn360"]["env"]["AIPLF_WORKSPACE"].endswith(".selflearn360/subjects")


def test_codex_force_replaces_nested_server_table_only(tmp_path: Path):
    path = tmp_path / ".codex/config.toml"
    path.parent.mkdir(parents=True)
    path.write_text(
        '[mcp_servers.selflearn360]\ncommand = "old"\nargs = []\n\n'
        '[mcp_servers.selflearn360.env]\nOLD = "value"\n\n'
        '[mcp_servers.other]\ncommand = "keep"\n'
    )
    install_mcp_configs(tmp_path, ["codex"], force=True)
    config = tomllib.loads(path.read_text())
    assert config["mcp_servers"]["selflearn360"]["command"] == str(Path(sys.executable).resolve())
    assert config["mcp_servers"]["other"]["command"] == "keep"
    assert "OLD" not in config["mcp_servers"]["selflearn360"]["env"]


def test_unknown_client_is_rejected(tmp_path: Path):
    with pytest.raises(ValueError, match="Unknown MCP client"):
        install_mcp_configs(tmp_path, ["unknown"])
