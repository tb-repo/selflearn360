"""Provider-neutral integration capability discovery and portable context exchange."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any
import json
import os

from .assessment import AssessmentService
from .orchestration import LearningService
from .workspace import slugify

SCHEMA_VERSION = "1.0"
OPERATIONS = (
    "journey_read", "journey_start", "curriculum_draft", "curriculum_approve",
    "session_record", "assessment_record", "research_retrieve", "evidence_record",
    "revision_read", "revision_record", "dashboard_read", "context_export", "context_import",
)


def capability_manifest() -> dict[str, Any]:
    """Describe capabilities actually provided by this local MCP adapter."""
    return {
        "schema_version": SCHEMA_VERSION,
        "adapter_id": "selflearn360.mcp.local",
        "adapter_version": "0.7.0.dev0",
        "host_name": None,
        "transport": "mcp",
        "authentication_mode": "local_process",
        "state_sync_mode": "live",
        "capabilities": {name: (bool(os.getenv("BRAVE_SEARCH_API_KEY", "").strip()) if name == "research_retrieve" else True) for name in OPERATIONS},
        "limitations": [
            "Local single-user workspace; no tenant isolation or hosted identity.",
            "Research retrieval is unavailable until the customer configures BRAVE_SEARCH_API_KEY." if not os.getenv("BRAVE_SEARCH_API_KEY", "").strip() else "Research retrieval is configured with a customer-supplied provider credential.",
            "Imported host updates are queued for review and do not silently overwrite canonical records.",
        ],
        "notes": "The host supplies the AI model. SelfLearn360 owns workflow state and persistence.",
    }


class ContextExchangeService:
    """Export portable learner snapshots and queue imported updates for explicit review."""

    def __init__(self, workspace_root: Path):
        self.root = Path(workspace_root).expanduser().resolve()
        self.learning = LearningService(self.root)

    def _subject_path(self, subject_id: str) -> Path:
        candidate = self.root / slugify(subject_id)
        if candidate.is_symlink():
            raise ValueError("Learning journey path cannot be a symbolic link.")
        path = candidate.resolve()
        if path.parent != self.root or not path.is_dir():
            raise ValueError("Learning journey was not found.")
        return path

    def export_context(self, subject_id: str) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        state = self.learning.get_learning_state(subject_id)
        records = {
            "learner_profile": state.get("learner_profile"),
            "curriculum": state.get("curriculum"),
            "progress": state.get("progress"),
            "sessions": state.get("recent_sessions", []),
            "assessments": self._read_json(path / "ASSESSMENTS.json"),
            "research_sources": self._read_json(path / "RESEARCH_SOURCES.json"),
            "claim_evidence": self._read_json(path / "CLAIM_EVIDENCE.json"),
            "revision_queue": self._read_json(path / "REVISION_QUEUE.json"),
        }
        return {
            "status": "exported",
            "package": {
                "schema_version": SCHEMA_VERSION,
                "journey_id": path.name,
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "sync_mode": "round_trip",
                "source_adapter": "selflearn360.mcp.local",
                "records": records,
                "proposed_updates": [],
                "provenance": {
                    "exporter": "SelfLearn360",
                    "canonical_state": True,
                    "host_assessments_independently_verified": False,
                },
                "warnings": [
                    "This is a portable snapshot, not a live connection.",
                    "Host-generated updates must be imported and reviewed before they affect canonical learner state.",
                ],
            },
        }

    def import_context(self, subject_id: str, package: dict[str, Any]) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not isinstance(package, dict):
            return {"status": "invalid", "message": "Context package must be a JSON object."}
        required = {"schema_version", "journey_id", "exported_at", "sync_mode", "records"}
        missing = sorted(required - package.keys())
        if missing:
            return {"status": "invalid", "message": "Missing required fields: " + ", ".join(missing)}
        if package.get("schema_version") != SCHEMA_VERSION:
            return {"status": "unsupported_schema", "supported_schema_version": SCHEMA_VERSION}
        if package.get("journey_id") != path.name:
            return {"status": "journey_mismatch", "message": "Package journey_id does not match the target journey."}
        if package.get("sync_mode") not in {"round_trip", "session_only"}:
            return {"status": "invalid", "message": "sync_mode must be round_trip or session_only."}
        try:
            exported_at = datetime.fromisoformat(str(package["exported_at"]).replace("Z", "+00:00"))
            if exported_at.tzinfo is None:
                raise ValueError("Timezone is required.")
        except ValueError:
            return {"status": "invalid", "message": "exported_at must be an ISO-8601 timestamp."}
        records = package.get("records")
        updates = package.get("proposed_updates", [])
        if not isinstance(records, dict) or not isinstance(updates, list) or len(updates) > 100:
            return {"status": "invalid", "message": "records must be an object and proposed_updates must be a list of at most 100 items."}
        if any(not isinstance(item, dict) for item in updates):
            return {"status": "invalid", "message": "Every proposed update must be a JSON object."}
        encoded = json.dumps(package, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        if len(encoded.encode("utf-8")) > 1_000_000:
            return {"status": "too_large", "message": "Context package exceeds the 1 MB import limit."}
        package_hash = sha256(encoded.encode("utf-8")).hexdigest()
        ledger_path = path / "CONTEXT_IMPORTS.json"
        ledger = self._read_json(ledger_path)
        if not isinstance(ledger, list):
            return {"status": "state_error", "message": "CONTEXT_IMPORTS.json must contain a JSON array."}
        existing = next((item for item in ledger if item.get("package_sha256") == package_hash), None)
        if existing:
            return {"status": "duplicate", "import_id": existing["import_id"], "review_status": existing.get("review_status"), "pending_review": existing.get("review_status") == "pending_learner_review"}
        import_id = "ctx_" + package_hash[:20]
        entry = {
            "import_id": import_id,
            "package_sha256": package_hash,
            "journey_id": path.name,
            "source_adapter": str(package.get("source_adapter", "unknown"))[:200],
            "exported_at": package["exported_at"],
            "imported_at": datetime.now(timezone.utc).isoformat(),
            "sync_mode": package["sync_mode"],
            "proposed_updates": updates,
            "review_status": "pending_learner_review",
            "canonical_state_changed": False,
            "note": "Imported updates are queued for review; no canonical learner records were modified.",
        }
        ledger.append(entry)
        self._write_json_atomic(ledger_path, ledger)
        return {
            "status": "queued_for_review",
            "import_id": import_id,
            "proposed_updates": len(updates),
            "canonical_state_changed": False,
            "next_action": "Review the imported updates and apply approved changes through the appropriate SelfLearn360 workflow tools.",
        }

    def apply_import(self, subject_id: str, import_id: str, learner_approved: bool) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        if not learner_approved:
            return {"status": "approval_not_granted", "canonical_state_changed": False}
        ledger_path = path / "CONTEXT_IMPORTS.json"
        ledger = self._read_json(ledger_path)
        if not isinstance(ledger, list):
            return {"status": "state_error", "message": "CONTEXT_IMPORTS.json must contain a JSON array."}
        entry = next((item for item in ledger if item.get("import_id") == import_id), None)
        if entry is None:
            return {"status": "not_found", "import_id": import_id}
        if entry.get("review_status") == "applied":
            return {"status": "already_applied", "import_id": import_id, "results": entry.get("apply_results", [])}
        if entry.get("review_status") == "apply_failed_or_partial":
            return {"status": "partial_requires_manual_reconciliation", "import_id": import_id, "results": entry.get("apply_results", [])}
        updates = entry.get("proposed_updates", [])
        allowed = {"session_record", "retrieval_practice", "assessment_record"}
        for index, update in enumerate(updates, start=1):
            if not isinstance(update, dict) or update.get("type") not in allowed:
                return {"status": "unsupported_update", "item": index, "message": "Only session_record, retrieval_practice and assessment_record updates can be applied."}
            if update["type"] == "session_record":
                if not str(update.get("summary", "")).strip():
                    return {"status": "invalid_update", "item": index, "message": "session_record requires summary."}
            elif update["type"] == "retrieval_practice":
                if not str(update.get("concept", "")).strip() or update.get("outcome") not in {"again", "hard", "good", "easy"}:
                    return {"status": "invalid_update", "item": index, "message": "retrieval_practice requires concept and a valid outcome."}
            else:
                if not isinstance(update.get("independent_performance", False), bool) or not isinstance(update.get("retention_check_passed", False), bool):
                    return {"status": "invalid_update", "item": index, "message": "Assessment performance and retention flags must be booleans."}
                if not str(update.get("competency", "")).strip() or not isinstance(update.get("items"), list) or not 1 <= len(update["items"]) <= 50:
                    return {"status": "invalid_update", "item": index, "message": "assessment_record requires competency and 1–50 assessment items."}
        assessment = AssessmentService(self.root)
        results = []
        for update in updates:
            kind = update["type"]
            if kind == "session_record":
                result = self.learning.record_learning_session(
                    path.name, str(update["summary"]),
                    str(update.get("learner_evidence", "")),
                    str(update.get("next_steps", "")),
                )
            elif kind == "retrieval_practice":
                result = self.learning.record_retrieval_practice(path.name, str(update["concept"]), str(update["outcome"]))
            else:
                result = assessment.record_assessment(
                    path.name, str(update["competency"]), update["items"],
                    update.get("independent_performance", False),
                    update.get("retention_check_passed", False),
                )
            results.append({"type": kind, **result})
        success = all(item.get("status") in {"recorded", "scheduled"} for item in results)
        entry["apply_results"] = results
        entry["review_status"] = "applied" if success else "apply_failed_or_partial"
        entry["applied_at"] = datetime.now(timezone.utc).isoformat()
        entry["canonical_state_changed"] = any(item.get("status") in {"recorded", "scheduled"} for item in results)
        self._write_json_atomic(ledger_path, ledger)
        return {
            "status": "applied" if success else "apply_failed_or_partial",
            "import_id": import_id,
            "results": results,
            "canonical_state_changed": entry["canonical_state_changed"],
        }

    def list_imports(self, subject_id: str) -> dict[str, Any]:
        path = self._subject_path(subject_id)
        ledger = self._read_json(path / "CONTEXT_IMPORTS.json")
        if not isinstance(ledger, list):
            return {"status": "state_error", "message": "CONTEXT_IMPORTS.json must contain a JSON array."}
        pending = [item for item in ledger if item.get("review_status") == "pending_learner_review"]
        return {
            "status": "found",
            "subject_id": path.name,
            "imports": pending,
            "count": len(pending),
            "canonical_state_changed": False,
        }

    @staticmethod
    def _read_json(path: Path) -> Any:
        if not path.exists():
            return []
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Stored context data is invalid JSON: {path.name}") from exc

    @staticmethod
    def _write_json_atomic(path: Path, data: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(f".{path.name}.tmp")
        temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        temp.replace(path)
