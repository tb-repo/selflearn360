"""SelfLearn360 MCP server. The host model teaches; this service owns learner state."""
from __future__ import annotations

import os
from typing import Any

from mcp.server import MCPServer

from .config import load_settings
from .orchestration import LearningService
from .prompts import CORE_POLICY

settings = load_settings()
service = LearningService(settings.workspace)
mcp = MCPServer("SelfLearn360")

WORKFLOW_GUIDANCE = """SelfLearn360 learning workflow:
1. Start or resume a journey and read its saved state before asking discovery questions.
2. Discover the learner's goal, starting point, constraints and available time conversationally.
3. Draft an outcome-based curriculum and save it as a draft.
4. Obtain explicit learner approval before activating the curriculum.
5. Teach interactively in the host conversation; give practice before solutions where suitable.
6. Record sessions and actual learner evidence. Session recording alone never changes competency.
7. Record competency assessments only against explicit outcomes and evidence.
8. Use retrieval-practice tools to schedule spaced revision.
9. Report progress from saved records; never invent source verification or learner achievement.
The MCP server stores local Markdown/JSON records. The connected AI host supplies the model and teaching conversation.
"""

@mcp.tool()
def start_learning_journey(
    topic: str,
    learning_goal: str = "",
    current_level: str = "Not assessed",
    minutes_per_week: int = 180,
) -> dict[str, Any]:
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
def save_curriculum_draft(
    subject_id: str,
    curriculum_markdown: str,
    replace_existing: bool = False,
) -> dict[str, Any]:
    """Save a proposed curriculum. Saving a draft does not approve or activate it."""
    return service.save_curriculum_draft(subject_id, curriculum_markdown, replace_existing)


@mcp.tool()
def approve_curriculum(
    subject_id: str,
    learner_approved: bool,
    replace_active_curriculum: bool = False,
) -> dict[str, Any]:
    """Activate a curriculum only after explicit learner approval."""
    return service.approve_curriculum(subject_id, learner_approved, replace_active_curriculum)


@mcp.tool()
def record_learning_session(
    subject_id: str,
    session_summary: str,
    learner_evidence: str = "",
    next_steps: str = "",
) -> dict[str, Any]:
    """Append a session record. This tool never awards competency by itself."""
    return service.record_learning_session(subject_id, session_summary, learner_evidence, next_steps)


@mcp.tool()
def record_competency_assessment(
    subject_id: str,
    competency: str,
    status: str,
    evidence: str,
    independent_performance: bool = False,
    retention_check_passed: bool = False,
) -> dict[str, Any]:
    """Record evidence against a curriculum outcome; mastery requires independence and retention."""
    return service.record_competency_assessment(
        subject_id, competency, status, evidence,
        independent_performance, retention_check_passed,
    )


@mcp.tool()
def record_retrieval_practice(subject_id: str, concept: str, outcome: str) -> dict[str, Any]:
    """Schedule spaced revision from a retrieval result: again, hard, good, or easy."""
    return service.record_retrieval_practice(subject_id, concept, outcome)


@mcp.tool()
def get_revision_queue(subject_id: str, include_future: bool = False) -> dict[str, Any]:
    """Return due revision items, optionally including future scheduled reviews."""
    return service.get_revision_queue(subject_id, include_future)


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
    import json
    return json.dumps(service.get_learning_state(subject_id), ensure_ascii=False, indent=2)


def main() -> None:
    transport = os.getenv("SELFLEARN360_MCP_TRANSPORT", "stdio").strip().lower()
    if transport == "stdio":
        mcp.run(transport="stdio")
        return
    if transport == "streamable-http":
        host = os.getenv("SELFLEARN360_MCP_HOST", "127.0.0.1").strip()
        if host not in {"127.0.0.1", "localhost", "::1"}:
            raise SystemExit(
                "Remote binding is disabled until an authenticated deployment is configured. "
                "Use loopback for local development."
            )
        port = int(os.getenv("SELFLEARN360_MCP_PORT", "8000"))
        mcp.run(transport="streamable-http", host=host, port=port)
        return
    raise SystemExit("SELFLEARN360_MCP_TRANSPORT must be stdio or streamable-http.")


if __name__ == "__main__":
    main()
