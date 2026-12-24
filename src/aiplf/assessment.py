"""Deterministic scoring and adaptive next-step recommendations."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import hashlib
import math

from .research import _atomic_json, _load_json
from .safety import assess


class AssessmentService:
    def __init__(self, workspace_root: Path):
        self.root = Path(workspace_root).expanduser().resolve()

    def _subject(self, subject_id: str) -> Path:
        from .workspace import slugify
        path = (self.root / slugify(subject_id)).resolve()
        if path.parent != self.root or not path.is_dir():
            raise ValueError("Learning journey was not found.")
        return path

    def record_assessment(
        self,
        subject_id: str,
        competency: str,
        items: list[dict[str, Any]],
        independent_performance: bool = False,
        retention_check_passed: bool = False,
    ) -> dict[str, Any]:
        path = self._subject(subject_id)
        curriculum = path / "CURRICULUM.md"
        if not curriculum.exists() or "**Status:** Approved" not in curriculum.read_text(encoding="utf-8"):
            return {"status": "curriculum_not_approved"}
        safety_text = competency + " " + " ".join(
            " ".join(str(item.get(key, "")) for key in ("question", "learner_response", "evidence"))
            for item in items if isinstance(item, dict)
        ) if isinstance(items, list) else competency
        safety = assess(safety_text)
        if safety.status == "block":
            return {"status": "blocked", "reason": safety.reason, "safe_alternative": safety.safe_alternative}
        if safety.status == "restrict":
            return {"status": "safety_review_required", "reason": safety.reason, "safe_alternative": safety.safe_alternative}
        if not competency.strip() or not isinstance(items, list) or not 1 <= len(items) <= 50:
            return {"status": "invalid", "message": "Provide a competency and 1–50 scored assessment items."}
        total = 0.0
        maximum = 0.0
        cleaned = []
        for index, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                return {"status": "invalid", "message": f"Item {index} must be an object."}
            question = str(item.get("question", "")).strip()
            response = str(item.get("learner_response", "")).strip()
            evidence = str(item.get("evidence", "")).strip()
            try:
                score = float(item.get("score"))
                max_score = float(item.get("max_score", 4))
            except (TypeError, ValueError):
                return {"status": "invalid", "message": f"Item {index} needs numeric score and max_score."}
            if not question or not response or not evidence or not math.isfinite(score) or not math.isfinite(max_score) or max_score <= 0 or score < 0 or score > max_score:
                return {"status": "invalid", "message": f"Item {index} requires question, learner response, evidence and a finite valid score (0–max_score)."}
            total += score
            maximum += max_score
            cleaned.append({
                "question": question,
                "learner_response": response,
                "evidence": evidence,
                "score": score,
                "max_score": max_score,
                "feedback": str(item.get("feedback", "")).strip(),
            })
        percent = round((total / maximum) * 100, 2)
        if percent >= 90 and independent_performance and retention_check_passed:
            status = "mastered"
            next_action = "Move to a transfer task or the next competency; schedule a later retention check."
        elif percent >= 80:
            status = "demonstrated"
            next_action = "Use a new scenario to test transfer and independence, then schedule a delayed retention check."
        elif percent >= 60:
            status = "practised"
            next_action = "Target the lowest-scoring items with a short re-teach, worked example and another practice attempt."
        else:
            status = "introduced"
            next_action = "Revisit prerequisite concepts, teach with a worked example, then retry a shorter formative assessment."
        lowest = sorted(cleaned, key=lambda item: item["score"] / item["max_score"])[:3]
        attempt = {
            "assessment_id": "as_" + hashlib.sha256(f"{competency}|{datetime.now(timezone.utc).isoformat()}".encode()).hexdigest()[:16],
            "competency": competency.strip(),
            "score_percent": percent,
            "status": status,
            "independent_performance_declared": independent_performance,
            "retention_check_passed_declared": retention_check_passed,
            "items": cleaned,
            "weakest_items": [item["question"] for item in lowest],
            "next_action": next_action,
            "assessor": "connected_ai_host",
            "scoring_note": "Scores and independence/retention flags are supplied by the host; SelfLearn360 calculates thresholds but does not independently observe learner performance.",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }
        assessments_file = path / "ASSESSMENTS.json"
        assessments = _load_json(assessments_file, [])
        assessments.append(attempt)
        _atomic_json(assessments_file, assessments)
        progress_file = path / "PROGRESS.md"
        progress = progress_file.read_text(encoding="utf-8") if progress_file.exists() else f"# PROGRESS — {path.name}\n"
        progress += (
            f"\n\n## Assessment — {attempt['recorded_at']}\n\n"
            f"- **Competency:** {competency}\n- **Score:** {percent}%\n- **Recommended status:** {status}\n"
            f"- **Assessment ID:** {attempt['assessment_id']}\n- **Adaptive next step:** {next_action}\n"
            "- **Integrity:** Scoring and performance flags are host-assessed, not independently verified by SelfLearn360.\n"
        )
        temp = progress_file.with_name(".PROGRESS.md.tmp")
        temp.write_text(progress, encoding="utf-8")
        temp.replace(progress_file)
        return {
            "status": "recorded",
            "assessment_id": attempt["assessment_id"],
            "score_percent": percent,
            "recommended_competency_status": status,
            "weakest_items": attempt["weakest_items"],
            "next_action": next_action,
            "independently_verified": False,
        }

    def dashboard(self, subject_id: str) -> dict[str, Any]:
        path = self._subject(subject_id)
        curriculum = (path / "CURRICULUM.md").read_text(encoding="utf-8") if (path / "CURRICULUM.md").exists() else ""
        assessments = _load_json(path / "ASSESSMENTS.json", [])
        sources = _load_json(path / "RESEARCH_SOURCES.json", [])
        claims = _load_json(path / "CLAIM_EVIDENCE.json", [])
        queue = _load_json(path / "REVISION_QUEUE.json", [])
        today = datetime.now(timezone.utc).date().isoformat()
        due = sorted([item for item in queue if item.get("due_date", "") <= today], key=lambda item: item.get("due_date", ""))
        latest_by_competency = {}
        for attempt in assessments:
            latest_by_competency[attempt["competency"]] = attempt
        mastered = sum(1 for attempt in latest_by_competency.values() if attempt.get("status") == "mastered")
        latest = assessments[-1] if assessments else None
        next_actions = []
        if "**Status:** Approved" not in curriculum:
            next_actions.append("Complete learner discovery, review the curriculum draft and obtain approval.")
        if due:
            next_actions.append(f"Complete {len(due)} due retrieval review(s).")
        if latest and latest.get("status") in {"introduced", "practised"}:
            next_actions.append(latest.get("next_action", "Practise the weakest assessment outcomes."))
        if not sources:
            next_actions.append("Research the approved curriculum using authoritative sources.")
        if not next_actions:
            next_actions.append("Continue the next approved module and collect independent performance evidence.")
        return {
            "status": "found",
            "subject_id": path.name,
            "curriculum_approved": "**Status:** Approved" in curriculum,
            "sessions_recorded": len(list((path / "sessions").glob("*.md"))) if (path / "sessions").exists() else 0,
            "assessments_recorded": len(assessments),
            "mastered_competencies_in_assessments": mastered,
            "research_sources": len(sources),
            "claim_evidence_records": len(claims),
            "revision_items_total": len(queue),
            "revision_items_due": due,
            "latest_assessment": latest,
            "next_actions": next_actions,
            "as_of": today,
            "independently_verified": False,
            "integrity_note": "Dashboard reflects saved records. It does not independently verify host-assessed scores, claims or learner performance.",
        }
