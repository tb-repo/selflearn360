from datetime import date, datetime, timezone
from pathlib import Path
import re


def slugify(topic: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
    if not slug:
        raise ValueError("Topic must contain at least one letter or number.")
    return slug[:70].rstrip("-")


def create_subject(root: Path, topic: str) -> Path:
    slug = slugify(topic)
    path = root / slug
    if path.exists():
        raise FileExistsError(f"Subject workspace already exists: {path}")
    (path / "learning-materials").mkdir(parents=True)
    (path / "sessions").mkdir()
    today = date.today().isoformat()
    (path / "CURRICULUM.md").write_text(
        f"""# CURRICULUM — {topic}\n\n**Framework version:** AIPLF 0.4.0  \n**Curriculum version:** 0.1.0  \n**Status:** Discovery in progress — Not approved  \n**Created:** {today}\n\n## Learning goal\n\nTo be defined with the learner during discovery.\n\n## Learner profile and starting point\n\nPending discovery and, where useful, a diagnostic activity.\n\n## Scope and boundaries\n\nPending discovery and safety assessment.\n\n## Curriculum map\n\nNot generated until learner discovery is sufficiently complete.\n\n## Approval\n\n- **Status:** Pending learner approval\n- **Approved on:** Not yet approved\n""",
        encoding="utf-8",
    )
    (path / "PROGRESS.md").write_text(
        f"""# PROGRESS — {topic}\n\n**Framework version:** AIPLF 0.4.0  \n**Curriculum version:** 0.1.0  \n**Record version:** 0.1.0  \n**Last updated:** {today}  \n**Programme status:** Discovery\n\n## Current position\n\n- **Stage:** Learner discovery\n- **Next action:** Answer the agent's discovery questions.\n- **Curriculum approval:** Pending\n\n## Learner profile\n\nPending discovery.\n\n## Competency ledger\n\nNo competencies assessed yet.\n\n## Session history\n\nNo learning sessions recorded yet.\n\n## Record integrity\n\nOnly observed learner performance may be recorded as evidence. Curriculum generation or lesson delivery does not establish competence.\n""",
        encoding="utf-8",
    )
    (path / "SOURCE_REGISTER.md").write_text(
        f"""# Source register — {topic}\n\nUse this register for substantial learning claims. Prefer primary and authoritative sources.\n\n| ID | Source / publisher | URL | Source type | Date checked | Claims supported | Confidence / caveats |\n|---|---|---|---|---|---|---|\n\nNo sources have been verified yet.\n""",
        encoding="utf-8",
    )
    (path / "README.md").write_text(
        f"""# {topic}\n\nThis subject workspace is managed by SelfLearn360 0.3.0 (AIPLF).\n\n- `CURRICULUM.md` — proposed learning contract.\n- `PROGRESS.md` — learner evidence and continuity record.\n- `SOURCE_REGISTER.md` — source provenance and verification.\n- `sessions/` — append-only session transcripts.\n- `learning-materials/` — reusable learning resources.\n\nThe curriculum remains unapproved until the learner explicitly approves it.\n""",
        encoding="utf-8",
    )
    return path


def append_session(path: Path, user_text: str, assistant_text: str) -> Path:
    sessions = path / "sessions"
    sessions.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    target = sessions / f"{stamp}.md"
    target.write_text(
        f"# Session {stamp}\n\n## Learner\n\n{user_text}\n\n## Agent\n\n{assistant_text}\n",
        encoding="utf-8",
    )
    return target


def recent_context(path: Path, max_chars: int = 14000) -> str:
    chunks = []
    for name in ("CURRICULUM.md", "PROGRESS.md", "SOURCE_REGISTER.md"):
        file = path / name
        if file.exists():
            chunks.append(f"\n\n--- {name} ---\n" + file.read_text(encoding="utf-8"))
    session_files = sorted((path / "sessions").glob("*.md"))[-5:]
    for file in session_files:
        chunks.append(f"\n\n--- {file.name} ---\n" + file.read_text(encoding="utf-8"))
    return "".join(chunks)[-max_chars:]
