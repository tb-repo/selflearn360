import asyncio
from pathlib import Path

from mcp import Client

from aiplf.assessment import AssessmentService
from aiplf.integration import ContextExchangeService
from aiplf.orchestration import LearningService
from aiplf.research import ResearchService


def test_in_process_mcp_protocol_lists_tools_and_calls_workflow(monkeypatch, tmp_path: Path):
    from aiplf import mcp_server

    monkeypatch.setattr(mcp_server, "service", LearningService(tmp_path))
    monkeypatch.setattr(mcp_server, "assessment_service", AssessmentService(tmp_path))
    monkeypatch.setattr(mcp_server, "research_service", ResearchService(tmp_path, api_key=""))
    monkeypatch.setattr(mcp_server, "context_service", ContextExchangeService(tmp_path))

    async def exercise():
        async with Client(mcp_server.mcp) as client:
            listed = await client.list_tools()
            names = {tool.name for tool in listed.tools}
            assessment_tool = next(tool for tool in listed.tools if tool.name == "record_adaptive_assessment")
            item_schema = assessment_tool.input_schema["properties"]["items"]["items"]
            if "$ref" in item_schema:
                item_schema = assessment_tool.input_schema["$defs"][item_schema["$ref"].rsplit("/", 1)[-1]]
            assert item_schema["properties"]["question"]["type"] == "string"
            assert item_schema["properties"]["score"]["type"] == "number"
            assert {
                "start_learning_journey",
                "research_learning_topic",
                "record_claim_evidence",
                "record_adaptive_assessment",
                "get_learning_dashboard",
                "get_integration_capabilities",
                "export_learner_context",
                "import_learner_context",
                "list_context_imports",
                "apply_context_import",
            }.issubset(names)

            result = await client.call_tool("start_learning_journey", {
                "topic": "Protocol Integration Test",
                "learning_goal": "Verify real MCP tool invocation",
            })
            assert not result.is_error
            assert result.structured_content["status"] == "created"

            dashboard = await client.call_tool("get_learning_dashboard", {
                "subject_id": "protocol-integration-test",
            })
            assert dashboard.structured_content["status"] == "found"

            manifest = await client.call_tool("get_integration_capabilities", {})
            assert manifest.structured_content["transport"] == "mcp"

            exported = await client.call_tool("export_learner_context", {
                "subject_id": "protocol-integration-test",
            })
            assert exported.structured_content["status"] == "exported"
            assert exported.structured_content["package"]["schema_version"] == "1.0"

            package = exported.structured_content["package"]
            package["proposed_updates"] = [{
                "type": "session_record",
                "summary": "MCP portable exchange test",
            }]
            imported = await client.call_tool("import_learner_context", {
                "subject_id": "protocol-integration-test",
                "package": package,
            })
            assert imported.structured_content["status"] == "queued_for_review"

            applied = await client.call_tool("apply_context_import", {
                "subject_id": "protocol-integration-test",
                "import_id": imported.structured_content["import_id"],
                "learner_approved": True,
            })
            assert applied.structured_content["status"] == "applied"

    asyncio.run(exercise())
