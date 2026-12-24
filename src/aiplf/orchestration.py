"""Deterministic learning workflow and portable learner-state persistence."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
import json
import os
import tempfile

from .safety import assess
from .workspace import append_session, create_subject, slugify


class LearningService:
    """Local-first orchestration service. The AI host supplies teaching; this service owns state."""

    def __init__(self, workspace_root: Path):
        self.root = Path(workspace_root).expanduser().resolve()

    def _subject_path(self, subject_id: str) -> Path:
        slug = slugify(subject_id)
        path = (self.root / slug).resolve()
        if path.parent != self.root:
            raise ValueError("Invalid subject identifier.")
        return path

    @staticmethod
    def _write_atomic(path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        handle = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        )
        temp_path = Path(handle.name)
        try:
            with handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_path, path)
        finally:
            if temp_path.exists():
                temp_path.unlink()

    @staticmethod
    def _safety_result(text: str) -> dict[str, str] | None:
        decision = assess(text)
        if decision.status == "allow":
            return None
        return {
            "safety_status": decision.status,
            "reason": decision.reason,
            "safe_alternative": decision.safe_alternative,
        }

    def start_learning(
        self, topic: str, learning_goal: str = "",
        current_level: str = "Not assessed",
        minutes_per_week: int = 180,
    ) -> dict[str, Any]:
        if not topic.strip():
            return {"status": "invalid", "message": "A learning topic is required."}
        if minutes_per_week < 15 or minutes_per_week > 10080:
            return {"status": "invalid", "message": "minutes_per_week must be between 15 and 10080."}
        safety = self._safety_result(f"{topic}\n{learning_goal}")
        if safety and safety["safety_status"] == "block":
            return {"status": "blocked", **safety}
        self.root.mkdir(parents=True, exist_ok=True)
        subject_id = slugify(topic)
        path = self._subject_path(subject_id)
        if path.exists():
            return {
                "status": "existing",
                "subject_id": subject_id,
                "topic": topic,
                "next_action": "Read the existing journey before asking the learner to repeat information.",
                "safety": safety or {"safety_status": "allow"},
            }
        path = create_subject(self.root, topic)
        profile = (
            f"# Learner discovery — {topic}\n\n"
            f"- **Learning goal supplied:** {learning_goal or 'To be clarified'}\n"
            f"- **Current level supplied:** {current_level}\n"
            f"- **Available time:** {minutes_per_week} minutes per week\n"
            f"- **Created:** {date.today().isoformat()}\n"
            f"- **Verification:** Learner-supplied context; not independently assessed.\n"
        )
        self._write_atomic(path / "LEARNER_PROFILE.md", profile)
        return {
            "status": "created",
            "subject_id": subject_id,
            "topic": topic,
            "workspace": str(path),
            "next_action": "Begin conversational discovery. Ask one useful question, then diagnose and draft an outcome-based curriculum.",
            "safety": safety or {"safety_status": "allow"},
        }

    def list_learning_journeys(self) -> dict[str, Any]:
        if not self.root.exists():
            return {"journeys": [], "count": 0}
        journeys = []
        for path in sorted(p for p in self.root.iterdir() if p.is_dir() and not p.is_symlink()):
            progress = path / "PROGRESS.md"
            status = "discovery"
            if progress.exists():
                for line in progress.read_text(encoding="utf-8").splitlines():
                    if line.startswith("**Programme status:**"):
                        status = line.split(":", 1)[1].strip().strip("*")
                        break
            journeys.append({"subject_id": path.name, "status": status})
        return {"journeys": journeys, "count": len(journeys)}

    def get_learning_state(self, subject_id: str) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not path.is_dir():
            return {"status": "not_found", "subject_id": subject_id}
        result: dict[str, Any] = {"status": "found", "subject_id": path.name}
        for filename in ("LEARNER_PROFILE.md", "CURRICULUM.md", "CURRICULUM_DRAFT.md", "PROGRESS.md", "SOURCE_REGISTER.md", "RESEARCH_REGISTER.md"):
            file = path / filename
            if file.exists():
                result[filename.lower().replace(".md", "")] = file.read_text(encoding="utf-8")
        for filename in ("RESEARCH_SOURCES.json", "CLAIM_EVIDENCE.json", "ASSESSMENTS.json", "REVISION_QUEUE.json", "CONTEXT_IMPORTS.json"):
            file = path / filename
            if file.exists():
                try:
                    records = json.loads(file.read_text(encoding="utf-8"))
                    result[filename.lower().replace(".json", "")] = records[-10:] if isinstance(records, list) else records
                except json.JSONDecodeError:
                    result[filename.lower().replace(".json", "")] = {"status": "state_error", "message": "Stored JSON is invalid."}
        session_files = sorted((path / "sessions").glob("*.md"))[-5:]
        result["recent_sessions"] = [
            {"filename": item.name, "content": item.read_text(encoding="utf-8")}
            for item in session_files
        ]
        result["next_action"] = (
            "Continue learner discovery and prepare a curriculum draft."
            if not (path / "CURRICULUM.md").read_text(encoding="utf-8").find("**Status:** Approved") >= 0
            else "Continue the next approved module, record learner evidence, and schedule retrieval practice."
        )
        return result

    def save_curriculum_draft(self, subject_id: str, curriculum_markdown: str, replace_existing: bool = False) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not path.is_dir():
            return {"status": "not_found", "subject_id": subject_id}
        if not curriculum_markdown.strip() or len(curriculum_markdown) > 100_000:
            return {"status": "invalid", "message": "Curriculum must contain 1–100000 characters."}
        safety = self._safety_result(curriculum_markdown)
        if safety:
            return {"status": "safety_review_required" if safety["safety_status"] == "restrict" else "blocked", **safety}
        draft = path / "CURRICULUM_DRAFT.md"
        if draft.exists() and not replace_existing:
            return {"status": "draft_exists", "message": "An existing draft was preserved. Review it or explicitly request replacement."}
        content = curriculum_markdown.strip()
        if "**Status:**" not in content:
            content = content.replace("\n", "\n", 1)
            content = f"{content}\n\n**Status:** DRAFT\n"
        self._write_atomic(draft, content.rstrip() + "\n")
        return {"status": "draft_saved", "subject_id": path.name, "file": str(draft), "approval_required": True}

    def approve_curriculum(
        self, subject_id: str, learner_approved: bool,
        replace_active_curriculum: bool = False,
    ) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not path.is_dir():
            return {"status": "not_found", "subject_id": subject_id}
        if not learner_approved:
            return {"status": "approval_not_granted", "message": "No curriculum changes were made."}
        draft = path / "CURRICULUM_DRAFT.md"
        if not draft.exists():
            return {"status": "draft_not_found", "message": "Create and review a curriculum draft first."}
        active = path / "CURRICULUM.md"
        current = active.read_text(encoding="utf-8") if active.exists() else ""
        if "**Status:** Approved" in current and not replace_active_curriculum:
            return {"status": "active_curriculum_exists", "message": "Explicitly confirm that the active curriculum may be replaced."}
        content = draft.read_text(encoding="utf-8")
        safety = self._safety_result(content)
        if safety:
            return {"status": "safety_review_required" if safety["safety_status"] == "restrict" else "blocked", **safety}
        if "**Status:** DRAFT" in content:
            content = content.replace("**Status:** DRAFT", "**Status:** Approved", 1)
        elif "**Status:**" in content:
            content = content.replace("**Status:**", "**Status:** Approved —", 1)
        else:
            content = content.rstrip() + "\n\n**Status:** Approved\n"
        self._write_atomic(active, content.rstrip() + "\n")
        draft.unlink()
        progress_file = path / "PROGRESS.md"
        progress = progress_file.read_text(encoding="utf-8") if progress_file.exists() else f"# PROGRESS — {path.name}\n"
        progress = progress.replace("**Programme status:** Discovery", "**Programme status:** Active", 1)
        progress = progress.replace("**Curriculum approval:** Pending", "**Curriculum approval:** Approved by learner", 1)
        progress += f"\n\n## Curriculum approval — {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n\n- Learner approval was explicitly confirmed through the SelfLearn360 workflow.\n"
        self._write_atomic(progress_file, progress)
        return {"status": "approved", "subject_id": path.name, "active_curriculum": str(active)}

    def record_learning_session(
        self, subject_id: str, session_summary: str,
        learner_evidence: str = "", next_steps: str = "",
    ) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not path.is_dir():
            return {"status": "not_found", "subject_id": subject_id}
        payload = "\n".join((session_summary, learner_evidence, next_steps))
        if not session_summary.strip():
            return {"status": "invalid", "message": "A session summary is required."}
        safety = self._safety_result(payload)
        if safety:
            return {"status": "safety_review_required" if safety["safety_status"] == "restrict" else "blocked", **safety}
        transcript = append_session(
            path,
            f"Session summary:\n{session_summary}\n\nLearner evidence:\n{learner_evidence or 'Not supplied.'}",
            f"Next steps:\n{next_steps or 'To be determined.'}",
        )
        progress_file = path / "PROGRESS.md"
        progress = progress_file.read_text(encoding="utf-8") if progress_file.exists() else f"# PROGRESS — {path.name}\n"
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        progress += (
            f"\n\n## Session recorded — {stamp}\n\n"
            f"- **Summary:** {session_summary}\n"
            f"- **Learner evidence:** {learner_evidence or 'Not supplied.'}\n"
            f"- **Next steps:** {next_steps or 'To be determined.'}\n"
            "- **Competency effect:** No competency status changed by session recording alone.\n"
        )
        self._write_atomic(progress_file, progress)
        return {"status": "recorded", "subject_id": path.name, "session_file": str(transcript), "competency_changed": False}

    def record_competency_assessment(
        self, subject_id: str, competency: str, status: str, evidence: str,
        independent_performance: bool = False, retention_check_passed: bool = False,
    ) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not path.is_dir():
            return {"status": "not_found", "subject_id": subject_id}
        allowed = {"introduced", "practised", "demonstrated", "mastered", "deferred"}
        status = status.strip().lower()
        if status not in allowed or not competency.strip() or not evidence.strip():
            return {"status": "invalid", "message": "Provide a competency, evidence, and one of: introduced, practised, demonstrated, mastered, deferred."}
        curriculum = path / "CURRICULUM.md"
        if not curriculum.exists() or "**Status:** Approved" not in curriculum.read_text(encoding="utf-8"):
            return {"status": "curriculum_not_approved", "message": "Approve the curriculum before recording outcome-level competency."}
        safety = self._safety_result(f"{competency}\n{evidence}")
        if safety:
            return {"status": "safety_review_required" if safety["safety_status"] == "restrict" else "blocked", **safety}
        if status == "mastered" and not (independent_performance and retention_check_passed):
            return {
                "status": "mastery_not_validated",
                "message": "Mastered requires both independent performance and a passed retention check. Use demonstrated until both are evidenced.",
            }
        progress_file = path / "PROGRESS.md"
        progress = progress_file.read_text(encoding="utf-8")
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        progress += (
            f"\n\n## Competency evidence — {stamp}\n\n"
            f"- **Competency:** {competency}\n- **Status:** {status.title()}\n"
            f"- **Evidence:** {evidence}\n"
            f"- **Independent performance:** {'Yes' if independent_performance else 'Not established'}\n"
            f"- **Retention check:** {'Passed' if retention_check_passed else 'Not passed / not performed'}\n"
        )
        self._write_atomic(progress_file, progress)
        return {"status": "recorded", "subject_id": path.name, "competency": competency, "competency_status": status}

    def record_retrieval_practice(self, subject_id: str, concept: str, outcome: str) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not path.is_dir():
            return {"status": "not_found", "subject_id": subject_id}
        outcome = outcome.strip().lower()
        if outcome not in {"again", "hard", "good", "easy"} or not concept.strip():
            return {"status": "invalid", "message": "Provide a concept and outcome: again, hard, good, or easy."}
        safety = self._safety_result(concept)
        if safety:
            return {"status": "safety_review_required" if safety["safety_status"] == "restrict" else "blocked", **safety}
        queue_file = path / "REVISION_QUEUE.json"
        try:
            queue = json.loads(queue_file.read_text(encoding="utf-8")) if queue_file.exists() else []
        except json.JSONDecodeError:
            return {"status": "state_error", "message": "Revision queue JSON is invalid; no changes were made."}
        item = next((x for x in queue if x.get("concept", "").casefold() == concept.casefold()), None)
        previous = int(item.get("interval_days", 0)) if item else 0
        intervals = {
            "again": 1,
            "hard": max(1, round(previous * 1.2)) if previous else 2,
            "good": max(2, round(previous * 2.0)) if previous else 4,
            "easy": max(3, round(previous * 2.5)) if previous else 7,
        }
        interval = intervals[outcome]
        today = date.today()
        entry = {
            "concept": concept,
            "last_reviewed": today.isoformat(),
            "last_outcome": outcome,
            "interval_days": interval,
            "due_date": (today + timedelta(days=interval)).isoformat(),
            "reviews": (int(item.get("reviews", 0)) + 1) if item else 1,
        }
        queue = [x for x in queue if x.get("concept", "").casefold() != concept.casefold()]
        queue.append(entry)
        self._write_atomic(queue_file, json.dumps(queue, indent=2, ensure_ascii=False) + "\n")
        return {"status": "scheduled", **entry}

    def get_revision_queue(self, subject_id: str, include_future: bool = False) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not path.is_dir():
            return {"status": "not_found", "subject_id": subject_id}
        queue_file = path / "REVISION_QUEUE.json"
        if not queue_file.exists():
            return {"status": "found", "items": [], "count": 0}
        try:
            queue = json.loads(queue_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {"status": "state_error", "message": "Revision queue JSON is invalid."}
        today = date.today().isoformat()
        items = sorted(
            [x for x in queue if include_future or x.get("due_date", "") <= today],
            key=lambda x: (x.get("due_date", ""), x.get("concept", "")),
        )
        return {"status": "found", "items": items, "count": len(items), "as_of": today}
