from pathlib import Path
from aiplf.workspace import create_subject, recent_context, slugify


def test_slugify():
    assert slugify("AWS Solution Architecture") == "aws-solution-architecture"


def test_creates_markdown_workspace(tmp_path: Path):
    path = create_subject(tmp_path, "Cloud Architecture")
    assert (path / "CURRICULUM.md").exists()
    assert (path / "PROGRESS.md").exists()
    assert (path / "SOURCE_REGISTER.md").exists()
    assert "not approved" in (path / "CURRICULUM.md").read_text().lower()
    assert "No competencies assessed yet" in (path / "PROGRESS.md").read_text()
    assert "CURRICULUM.md" in recent_context(path)
