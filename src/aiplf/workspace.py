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
        f"""# CURRICULUM — {topic}

**Framework version:** AIPLF 0.7.0.dev0  
**Curriculum version:** 0.1.0  
**Status:** Discovery in progress — Not approved  
**Created:** {today}

## Learning goal

To be defined with the learner during discovery.

## Learner profile and starting point

Pending discovery and, where useful, a diagnostic activity.

## Scope and boundaries

Pending discovery and safety assessment.

## Curriculum map

Not generated until learner discovery is sufficiently complete.

## Approval

- **Status:** Pending learner approval
- **Approved on:** Not yet approved
""",
        encoding="utf-8",
    )
    (path / "PROGRESS.md").write_text(
        f"""# PROGRESS — {topic}

**Framework version:** AIPLF 0.7.0.dev0  
**Curriculum version:** 0.1.0  
**Record version:** 0.1.0  
**Last updated:** {today}  
**Programme status:** Discovery

## Current position

- **Stage:** Learner discovery
- **Next action:** Answer the agent's discovery questions.
- **Curriculum approval:** Pending

## Learner profile

Pending discovery.

## Competency ledger

No competencies assessed yet.

## Session history

No learning sessions recorded yet.

## Record integrity

Only observed learner performance may be recorded as evidence. Curriculum generation or lesson delivery does not establish competence.
""",
        encoding="utf-8",
    )
    (path / "SOURCE_REGISTER.md").write_text(
        f"""# Source register — {topic}

Use this register for substantial learning claims. Prefer primary and authoritative sources.

| ID | Source / publisher | URL | Source type | Date checked | Claims supported | Confidence / caveats |
|---|---|---|---|---|---|---|

No sources have been verified yet.
""",
        encoding="utf-8",
    )
    (path / "README.md").write_text(
        f"""# {topic}

This subject workspace is managed by SelfLearn360 0.7.0.dev0 (AIPLF).

- `CURRICULUM.md` — proposed learning contract.
- `PROGRESS.md` — learner evidence and continuity record.
- `SOURCE_REGISTER.md` — manually curated source register.
- `RESEARCH_REGISTER.md` — generated index of retrieved web sources.
- `RESEARCH_SOURCES.json` — retrieved source metadata and snippets.
- `CLAIM_EVIDENCE.json` — claim-to-source evidence records.
- `ASSESSMENTS.json` — item-level assessment history.
- `REVISION_QUEUE.json` — scheduled retrieval practice.
- `sessions/` — append-only session transcripts.
- `learning-materials/` — reusable learning resources.

The curriculum remains unapproved until the learner explicitly approves it.
""",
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
    for name in ("CURRICULUM.md", "PROGRESS.md", "SOURCE_REGISTER.md", "RESEARCH_REGISTER.md"):
        file = path / name
        if file.exists():
            chunks.append(f"\n\n--- {name} ---\n" + file.read_text(encoding="utf-8"))
    session_files = sorted((path / "sessions").glob("*.md"))[-5:]
    for file in session_files:
        chunks.append(f"\n\n--- {file.name} ---\n" + file.read_text(encoding="utf-8"))
    return "".join(chunks)[-max_chars:]
