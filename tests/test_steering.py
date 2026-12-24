from pathlib import Path

from aiplf.steering import STEERING_BODY, install_steering


def test_install_all_platforms(tmp_path: Path):
    written = install_steering(tmp_path, ["all"])
    expected = [
        "AIPLF_STEERING.md",
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        ".github/copilot-instructions.md",
        ".cursor/rules/aiplf-learning.mdc",
        ".kiro/steering/aiplf-learning.md",
        "integrations/chat/AIPLF_CHAT_INSTRUCTIONS.md",
        "integrations/chat/AIPLF_STEERING_KNOWLEDGE.md",
    ]
    for rel in expected:
        assert (tmp_path / rel).exists(), rel
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8") == STEERING_BODY.rstrip() + "\n"
    assert "@AGENTS.md" in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert len(written) == len(expected)


def test_installer_preserves_existing_file_unless_force(tmp_path: Path):
    existing = tmp_path / "AGENTS.md"
    existing.write_text("user instructions\n", encoding="utf-8")
    install_steering(tmp_path, ["codex"])
    assert existing.read_text(encoding="utf-8") == "user instructions\n"
    install_steering(tmp_path, ["codex"], force=True)
    assert existing.read_text(encoding="utf-8") == STEERING_BODY.rstrip() + "\n"


def test_unknown_platform_rejected(tmp_path: Path):
    try:
        install_steering(tmp_path, ["unknown"])
    except ValueError as exc:
        assert "Unknown platform" in str(exc)
    else:
        raise AssertionError("unknown platform should fail")
