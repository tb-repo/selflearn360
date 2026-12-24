def test_cli_imports():
    from aiplf.cli import app
    assert app is not None


def test_cli_exposes_automation_commands():
    from typer.testing import CliRunner
    from aiplf.cli import app
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    for command in ("start", "chat", "design", "approve", "checkpoint", "status", "list-subjects"):
        assert command in result.stdout
