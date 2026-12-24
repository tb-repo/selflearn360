import asyncio
from pathlib import Path

from mcp import Client

from aiplf.assessment import AssessmentService
from aiplf.orchestration import LearningService
from aiplf.research import ResearchService


def test_in_process_mcp_protocol_lists_tools_and_calls_workflow(monkeypatch, tmp_path: Path):
    from aiplf import mcp_server

    monkeypatch.setattr(mcp_server, "service", LearningService(tmp_path))
    monkeypatch.setattr(mcp_server, "assessment_service", AssessmentService(tmp_path))
    monkeypatch.setattr(mcp_server, "research_service", ResearchService(tmp_path, api_key=""))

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
            }.issubset(names)
            result = await client.call_tool("start_learning_journey", {
                "topic": "Protocol Integration Test",
                "learning_goal": "Verify real MCP tool invocation",
            })
            assert result.is_error is False
            assert result.structured_content["status"] == "created"
            dashboard = await client.call_tool("get_learning_dashboard", {
                "subject_id": "protocol-integration-test",
            })
            assert dashboard.structured_content["status"] == "found"

    asyncio.run(exercise())
