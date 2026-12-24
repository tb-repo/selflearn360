"""SelfLearn360 MCP server. The host model teaches; this service owns learner state."""
from __future__ import annotations

import json
import os
from typing import Any, Literal

from mcp.server import MCPServer
from pydantic import BaseModel, Field

from .assessment import AssessmentService
from .integration import ContextExchangeService, capability_manifest
from .config import load_settings
from .orchestration import LearningService
from .prompts import CORE_POLICY
from .research import ResearchConfigurationError, ResearchProviderError, ResearchService

settings = load_settings()
service = LearningService(settings.workspace)
research_service = ResearchService(settings.workspace)
assessment_service = AssessmentService(settings.workspace)
context_service = ContextExchangeService(settings.workspace)
mcp = MCPServer("SelfLearn360")

class ContextPackage(BaseModel):
    schema_version: str
    journey_id: str
    exported_at: str
    sync_mode: Literal["round_trip", "session_only"]
    records: dict[str, Any]
    source_adapter: str = "unknown"
    proposed_updates: list[dict[str, Any]] = Field(default_factory=list)
    provenance: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)


class AssessmentItem(BaseModel):
    question: str = Field(description="Question or practical task presented to the learner.")
    learner_response: str = Field(description="The learner's response or submitted work.")
    evidence: str = Field(description="Observable evidence used by the host to score the response.")
    score: float = Field(ge=0, description="Awarded score for this item.")
    max_score: float = Field(default=4.0, gt=0, le=100, description="Maximum possible score for this item.")
    feedback: str = Field(default="", description="Optional formative feedback.")


WORKFLOW_GUIDANCE = """SelfLearn360 learning workflow:
1. Start or resume a journey and read its saved state before asking discovery questions.
2. Discover the learner's goal, starting point, constraints and available time conversationally.
3. Draft an outcome-based curriculum and save it as a draft.
4. Obtain explicit learner approval before activating the curriculum.
5. Research the approved scope using authoritative sources; preserve source IDs, URLs, retrieval dates and exact passages.
6. Teach interactively in the host conversation; give practice before solutions where suitable.
7. Record sessions and actual learner evidence. Session recording alone never changes competency.
8. Score assessment items against a declared rubric; use the adaptive next action and retain the item-level evidence.
9. Record claim-to-source evidence with exact quotations. Host assessments are not independent fact-checks.
10. Use retrieval-practice tools to schedule spaced revision and check the dashboard for due work.
11. Report only what saved records support; distinguish retrieved, host-assessed and independently verified evidence.
The MCP server stores local Markdown/JSON records. The connected AI host supplies the model and teaching conversation.
"""

@mcp.tool()
def get_integration_capabilities() -> dict[str, Any]:
    """Return the capability manifest for this SelfLearn360 adapter and its sync mode."""
    return capability_manifest()


@mcp.tool()
def export_learner_context(subject_id: str) -> dict[str, Any]:
    """Export a versioned, portable snapshot of the learner journey for non-MCP or other AI hosts."""
    try:
        return context_service.export_context(subject_id)
    except ValueError as exc:
        return {"status": "error", "message": str(exc)}


@mcp.tool()
def import_learner_context(subject_id: str, package: ContextPackage) -> dict[str, Any]:
    """Queue a portable context package for review; imported data never silently overwrites canonical state."""
    try:
        return context_service.import_context(subject_id, package.model_dump())
    except ValueError as exc:
        return {"status": "error", "message": str(exc)}


@mcp.tool()
def apply_context_import(subject_id: str, import_id: str, learner_approved: bool) -> dict[str, Any]:
    """Apply reviewed portable updates only after explicit learner approval."""
    try:
        return context_service.apply_import(subject_id, import_id, learner_approved)
    except ValueError as exc:
        return {"status": "error", "message": str(exc)}


@mcp.tool()
def list_context_imports(subject_id: str) -> dict[str, Any]:
    """List portable context imports awaiting learner review."""
    try:
        return context_service.list_imports(subject_id)
    except ValueError as exc:
        return {"status": "error", "message": str(exc)}


@mcp.tool()
def start_learning_journey(topic: str, learning_goal: str = "", current_level: str = "Not assessed", minutes_per_week: int = 180) -> dict[str, Any]:
    """Create or resume a learner journey and return its next orchestration action."""
    return service.start_learning(topic, learning_goal, current_level, minutes_per_week)


@mcp.tool()
def list_learning_journeys() -> dict[str, Any]:
    """List learning journeys persisted in the configured SelfLearn360 workspace."""
    return service.list_learning_journeys()


@mcp.tool()
def get_learning_state(subject_id: str) -> dict[str, Any]:
    """Read learner profile, curriculum, progress, sources and recent session evidence."""
    return service.get_learning_state(subject_id)


@mcp.tool()
def save_curriculum_draft(subject_id: str, curriculum_markdown: str, replace_existing: bool = False) -> dict[str, Any]:
    """Save a proposed curriculum. Saving a draft does not approve or activate it."""
    return service.save_curriculum_draft(subject_id, curriculum_markdown, replace_existing)


@mcp.tool()
def approve_curriculum(subject_id: str, learner_approved: bool, replace_active_curriculum: bool = False) -> dict[str, Any]:
    """Activate a curriculum only after explicit learner approval."""
    return service.approve_curriculum(subject_id, learner_approved, replace_active_curriculum)


@mcp.tool()
def record_learning_session(subject_id: str, session_summary: str, learner_evidence: str = "", next_steps: str = "") -> dict[str, Any]:
    """Append a session record. This tool never awards competency by itself."""
    return service.record_learning_session(subject_id, session_summary, learner_evidence, next_steps)


@mcp.tool()
def record_competency_assessment(subject_id: str, competency: str, status: str, evidence: str, independent_performance: bool = False, retention_check_passed: bool = False) -> dict[str, Any]:
    """Record evidence against a curriculum outcome; mastery requires independence and retention."""
    return service.record_competency_assessment(subject_id, competency, status, evidence, independent_performance, retention_check_passed)


@mcp.tool()
def record_adaptive_assessment(subject_id: str, competency: str, items: list[AssessmentItem], independent_performance: bool = False, retention_check_passed: bool = False) -> dict[str, Any]:
    """Score 1–50 rubric items and return an evidence-linked competency recommendation and adaptive next step."""
    return assessment_service.record_assessment(
        subject_id, competency, [item.model_dump() for item in items],
        independent_performance, retention_check_passed,
    )


@mcp.tool()
def get_learning_dashboard(subject_id: str) -> dict[str, Any]:
    """Summarise saved learning progress, assessment trends, research provenance and due revision actions."""
    return assessment_service.dashboard(subject_id)


@mcp.tool()
def record_retrieval_practice(subject_id: str, concept: str, outcome: str) -> dict[str, Any]:
    """Schedule spaced revision from a retrieval result: again, hard, good, or easy."""
    return service.record_retrieval_practice(subject_id, concept, outcome)


@mcp.tool()
def get_revision_queue(subject_id: str, include_future: bool = False) -> dict[str, Any]:
    """Return due revision items, optionally including future scheduled reviews."""
    return service.get_revision_queue(subject_id, include_future)


@mcp.tool()
def research_learning_topic(subject_id: str, query: str, country: str = "IN", max_tokens: int = 4096) -> dict[str, Any]:
    """Search and retrieve source-grounded research context using Brave LLM Context; requires BRAVE_SEARCH_API_KEY."""
    try:
        return research_service.research(subject_id, query, country, max_tokens)
    except (ResearchConfigurationError, ResearchProviderError, ValueError) as exc:
        return {"status": "error", "message": str(exc)}


@mcp.tool()
def list_research_sources(subject_id: str) -> dict[str, Any]:
    """List source records retrieved for a learning journey."""
    try:
        return research_service.list_sources(subject_id)
    except (ResearchProviderError, ValueError) as exc:
        return {"status": "error", "message": str(exc)}


@mcp.tool()
def get_research_source(subject_id: str, source_id: str) -> dict[str, Any]:
    """Read a stored source record and its retrieved content snippets."""
    try:
        return research_service.get_source(subject_id, source_id)
    except (ResearchProviderError, ValueError) as exc:
        return {"status": "error", "message": str(exc)}


@mcp.tool()
def record_claim_evidence(subject_id: str, claim: str, source_id: str, exact_quote: str, assessment: str, rationale: str) -> dict[str, Any]:
    """Record host-assessed claim support against a verbatim quote present in a retrieved source."""
    try:
        return research_service.record_claim_evidence(subject_id, claim, source_id, exact_quote, assessment, rationale)
    except (ResearchProviderError, ValueError) as exc:
        return {"status": "error", "message": str(exc)}


@mcp.resource("selflearn360://framework/policy")
def learning_policy() -> str:
    """Return the canonical AIPLF learning and safety policy."""
    return CORE_POLICY


@mcp.resource("selflearn360://framework/workflow")
def learning_workflow() -> str:
    """Return the canonical SelfLearn360 orchestration workflow."""
    return WORKFLOW_GUIDANCE


@mcp.resource("selflearn360://journeys/{subject_id}")
def journey_resource(subject_id: str) -> str:
    """Read a journey as JSON through the MCP resource interface."""
    return json.dumps(service.get_learning_state(subject_id), ensure_ascii=False, indent=2)


@mcp.resource("selflearn360://research/{subject_id}")
def research_resource(subject_id: str) -> str:
    """Read source provenance and claim evidence for a learning journey."""
    try:
        return json.dumps({
            "sources": research_service.list_sources(subject_id),
            "claim_evidence": _read_claim_evidence(subject_id),
        }, ensure_ascii=False, indent=2)
    except (ResearchProviderError, ValueError) as exc:
        return json.dumps({"status": "error", "message": str(exc)})


def _read_claim_evidence(subject_id: str) -> list[dict[str, Any]]:
    path = research_service._subject(subject_id) / "CLAIM_EVIDENCE.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    transport = os.getenv("SELFLEARN360_MCP_TRANSPORT", "stdio").strip().lower()
    if transport == "stdio":
        mcp.run(transport="stdio")
        return
    if transport == "streamable-http":
        host = os.getenv("SELFLEARN360_MCP_HOST", "127.0.0.1").strip()
        if host not in {"127.0.0.1", "localhost", "::1"}:
            raise SystemExit("Remote binding is disabled until an authenticated deployment is configured. Use loopback for local development.")
        port = int(os.getenv("SELFLEARN360_MCP_PORT", "8000"))
        mcp.run(transport="streamable-http", host=host, port=port)
        return
    raise SystemExit("SELFLEARN360_MCP_TRANSPORT must be stdio or streamable-http.")


if __name__ == "__main__":
    main()
