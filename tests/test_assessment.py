from pathlib import Path

from aiplf.assessment import AssessmentService
from aiplf.orchestration import LearningService


def _approved(tmp_path: Path) -> str:
    service = LearningService(tmp_path)
    subject = service.start_learning("Python")["subject_id"]
    service.save_curriculum_draft(subject, "# Python\n\n**Status:** DRAFT\n")
    service.approve_curriculum(subject, True)
    return subject


def test_assessment_scoring_and_adaptive_recommendations(tmp_path: Path):
    subject = _approved(tmp_path)
    service = AssessmentService(tmp_path)
    items = [
        {"question": "Explain functions", "learner_response": "Reusable blocks", "evidence": "Oral explanation", "score": 3, "max_score": 4},
        {"question": "Use arguments", "learner_response": "Used positional args", "evidence": "Working code", "score": 4, "max_score": 4},
    ]
    result = service.record_assessment(subject, "Function fundamentals", items)
    assert result["status"] == "recorded"
    assert result["score_percent"] == 87.5
    assert result["recommended_competency_status"] == "demonstrated"
    assert "new scenario" in result["next_action"]


def test_mastery_requires_high_score_independence_and_retention(tmp_path: Path):
    subject = _approved(tmp_path)
    service = AssessmentService(tmp_path)
    item = [{"question": "Implement", "learner_response": "Working implementation", "evidence": "Independent practical task", "score": 4, "max_score": 4}]
    no_retention = service.record_assessment(subject, "Implementation", item, True, False)
    mastered = service.record_assessment(subject, "Implementation", item, True, True)
    assert no_retention["recommended_competency_status"] == "demonstrated"
    assert mastered["recommended_competency_status"] == "mastered"
    assert mastered["independently_verified"] is False


def test_assessment_requires_approved_curriculum_and_item_evidence(tmp_path: Path):
    service = LearningService(tmp_path)
    subject = service.start_learning("Databases")["subject_id"]
    assessor = AssessmentService(tmp_path)
    item = [{"question": "Explain indexes", "learner_response": "B-tree", "evidence": "Answer", "score": 3}]
    assert assessor.record_assessment(subject, "Indexes", item)["status"] == "curriculum_not_approved"
    service.save_curriculum_draft(subject, "# DB\n\n**Status:** DRAFT")
    service.approve_curriculum(subject, True)
    item[0]["evidence"] = ""
    assert assessor.record_assessment(subject, "Indexes", item)["status"] == "invalid"


def test_assessment_rejects_non_finite_scores(tmp_path: Path):
    subject = _approved(tmp_path)
    item = [{"question": "Test", "learner_response": "Answer", "evidence": "Observed", "score": float("nan")}]
    result = AssessmentService(tmp_path).record_assessment(subject, "Test", item)
    assert result["status"] == "invalid"


def test_dashboard_summarises_progress_and_due_revision(tmp_path: Path):
    subject = _approved(tmp_path)
    learning = LearningService(tmp_path)
    learning.record_retrieval_practice(subject, "Functions", "again")
    assessor = AssessmentService(tmp_path)
    strong = [{"question": "Implement", "learner_response": "Working code", "evidence": "Independent task", "score": 4}]
    weak = [{"question": "Implement", "learner_response": "Partial code", "evidence": "Follow-up task", "score": 2}]
    assessor.record_assessment(subject, "Functions", strong, True, True)
    assessor.record_assessment(subject, "Functions", weak)
    dashboard = assessor.dashboard(subject)
    assert dashboard["curriculum_approved"] is True
    assert dashboard["revision_items_total"] == 1
    assert dashboard["sessions_recorded"] == 0
    assert dashboard["mastered_competencies_in_assessments"] == 0
    assert dashboard["independently_verified"] is False
