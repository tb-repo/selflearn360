import json
from pathlib import Path
from types import SimpleNamespace

from typer.testing import CliRunner

from aiplf import cli
from aiplf.integration import ContextExchangeService
from aiplf.orchestration import LearningService


def test_cli_file_exchange_round_trip(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(cli, "load_settings", lambda: SimpleNamespace(workspace=tmp_path))
    LearningService(tmp_path).start_learning("CLI Exchange")

    exported_file = tmp_path / "portable-context.json"
    result = CliRunner().invoke(cli.app, [
        "context-export", "cli-exchange", "--output", str(exported_file),
    ])
    assert result.exit_code == 0, result.output
    package = json.loads(exported_file.read_text(encoding="utf-8"))
    package["source_adapter"] = "chat-only-assistant"
    package["proposed_updates"] = [{
        "type": "session_record",
        "summary": "Completed a chat-based learning session.",
        "learner_evidence": "Learner explained the topic in their own words.",
    }]
    incoming_file = tmp_path / "incoming-context.json"
    incoming_file.write_text(json.dumps(package), encoding="utf-8")

    imported = CliRunner().invoke(cli.app, [
        "context-import", "cli-exchange", "--input", str(incoming_file),
    ])
    assert imported.exit_code == 0, imported.output
    queued = ContextExchangeService(tmp_path).list_imports("cli-exchange")
    assert queued["count"] == 1
    import_id = queued["imports"][0]["import_id"]

    applied = CliRunner().invoke(cli.app, [
        "context-apply", "cli-exchange", import_id, "--approve",
    ])
    assert applied.exit_code == 0, applied.output
    assert "applied" in applied.output
