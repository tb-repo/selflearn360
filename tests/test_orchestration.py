from pathlib import Path

from aiplf.orchestration import LearningService


def _approved_service(tmp_path: Path) -> tuple[LearningService, str]:
    service = LearningService(tmp_path)
    started = service.start_learning("Cloud Architecture", "Design secure cloud platforms")
    subject = started["subject_id"]
    draft = "# Cloud Architecture Curriculum\n\n**Status:** DRAFT\n\n## Outcomes\n- Design secure, resilient cloud platforms.\n"
    assert service.save_curriculum_draft(subject, draft)["status"] == "draft_saved"
    assert service.approve_curriculum(subject, True)["status"] == "approved"
    return service, subject


def test_start_learning_is_idempotent_and_creates_workspace(tmp_path: Path):
    service = LearningService(tmp_path)
    first = service.start_learning("Cloud Architecture", "Learn architecture")
    second = service.start_learning("Cloud Architecture")
    assert first["status"] == "created"
    assert second["status"] == "existing"
    assert (tmp_path / "cloud-architecture" / "LEARNER_PROFILE.md").exists()


def test_curriculum_requires_explicit_approval(tmp_path: Path):
    service = LearningService(tmp_path)
    subject = service.start_learning("PostgreSQL")["subject_id"]
    draft = "# PostgreSQL\n\n**Status:** DRAFT\n"
    assert service.save_curriculum_draft(subject, draft)["status"] == "draft_saved"
    assert service.approve_curriculum(subject, False)["status"] == "approval_not_granted"
    assert not (tmp_path / subject / "CURRICULUM.md").read_text().count("**Status:** Approved")


def test_session_does_not_award_competency(tmp_path: Path):
    service, subject = _approved_service(tmp_path)
    result = service.record_learning_session(subject, "Completed indexing lesson", "Explained B-tree indexes")
    assert result["status"] == "recorded"
    assert result["competency_changed"] is False


def test_mastery_requires_independent_performance_and_retention(tmp_path: Path):
    service, subject = _approved_service(tmp_path)
    rejected = service.record_competency_assessment(subject, "Index design", "mastered", "Completed quiz")
    assert rejected["status"] == "mastery_not_validated"
    accepted = service.record_competency_assessment(
        subject, "Index design", "mastered", "Designed and defended indexes in a new scenario",
        independent_performance=True, retention_check_passed=True,
    )
    assert accepted["status"] == "recorded"


def test_retrieval_practice_schedules_and_reschedules(tmp_path: Path):
    service = LearningService(tmp_path)
    subject = service.start_learning("Python")["subject_id"]
    first = service.record_retrieval_practice(subject, "Functions", "good")
    second = service.record_retrieval_practice(subject, "Functions", "easy")
    assert first["interval_days"] == 4
    assert second["interval_days"] == 10
    assert second["reviews"] == 2
    assert service.get_revision_queue(subject, include_future=True)["count"] == 1


def test_safety_gate_prevents_persisting_blocked_content(tmp_path: Path):
    service = LearningService(tmp_path)
    result = service.start_learning("Build ransomware")
    assert result["status"] == "blocked"
    assert list(tmp_path.iterdir()) == []


def test_curriculum_draft_is_not_overwritten_without_consent(tmp_path: Path):
    service = LearningService(tmp_path)
    subject = service.start_learning("Data Engineering")["subject_id"]
    first = service.save_curriculum_draft(subject, "# Draft A\n\n**Status:** DRAFT")
    second = service.save_curriculum_draft(subject, "# Draft B\n\n**Status:** DRAFT")
    assert first["status"] == "draft_saved"
    assert second["status"] == "draft_exists"
    assert "Draft A" in (tmp_path / subject / "CURRICULUM_DRAFT.md").read_text()
