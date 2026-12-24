from pathlib import Path

from aiplf.integration import ContextExchangeService, capability_manifest
from aiplf.orchestration import LearningService


def _journey(tmp_path: Path) -> str:
    return LearningService(tmp_path).start_learning("Universal Integration")["subject_id"]


def test_capability_manifest_is_explicit_and_provider_neutral(monkeypatch):
    monkeypatch.delenv("BRAVE_SEARCH_API_KEY", raising=False)
    manifest = capability_manifest()
    assert manifest["adapter_id"] == "selflearn360.mcp.local"
    assert manifest["transport"] == "mcp"
    assert manifest["state_sync_mode"] == "live"
    assert manifest["capabilities"]["context_export"] is True
    assert manifest["capabilities"]["context_import"] is True
    assert manifest["capabilities"]["research_retrieve"] is False
    assert any("BRAVE_SEARCH_API_KEY" in item for item in manifest["limitations"])


def test_export_import_is_round_trip_and_review_gated(tmp_path: Path):
    subject = _journey(tmp_path)
    service = ContextExchangeService(tmp_path)
    exported = service.export_context(subject)
    package = exported["package"]
    assert package["schema_version"] == "1.0"
    assert package["journey_id"] == subject
    assert package["sync_mode"] == "round_trip"
    assert package["records"]["curriculum"]

    package["source_adapter"] = "portable-chatbot"
    package["proposed_updates"] = [{
        "type": "session_record",
        "summary": "Reviewed basic concepts in a chatbot without MCP.",
        "learner_evidence": "Learner explained the concepts in their own words.",
    }]
    imported = service.import_context(subject, package)
    assert imported["status"] == "queued_for_review"
    assert imported["canonical_state_changed"] is False
    pending = service.list_imports(subject)
    assert pending["count"] == 1
    assert pending["imports"][0]["review_status"] == "pending_learner_review"
    import_id = imported["import_id"]
    assert service.apply_import(subject, import_id, False)["status"] == "approval_not_granted"
    applied = service.apply_import(subject, import_id, True)
    assert applied["status"] == "applied"
    assert applied["canonical_state_changed"] is True
    assert "Reviewed basic concepts" in (tmp_path / subject / "PROGRESS.md").read_text(encoding="utf-8")

    duplicate = service.import_context(subject, package)
    assert duplicate["status"] == "duplicate"
    assert service.list_imports(subject)["count"] == 0


def test_import_rejects_wrong_journey_and_schema(tmp_path: Path):
    subject = _journey(tmp_path)
    service = ContextExchangeService(tmp_path)
    package = service.export_context(subject)["package"]
    package["journey_id"] = "another-journey"
    assert service.import_context(subject, package)["status"] == "journey_mismatch"
    package["journey_id"] = subject
    package["schema_version"] = "99.0"
    assert service.import_context(subject, package)["status"] == "unsupported_schema"


def test_import_rejects_invalid_update_shape(tmp_path: Path):
    subject = _journey(tmp_path)
    service = ContextExchangeService(tmp_path)
    package = service.export_context(subject)["package"]
    package["proposed_updates"] = ["not-an-object"]
    assert service.import_context(subject, package)["status"] == "invalid"
