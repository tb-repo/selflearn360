import json
from pathlib import Path

import pytest

from aiplf.orchestration import LearningService
from aiplf.research import ResearchService, ResearchConfigurationError


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, limit):
        return self.payload


def _journey(tmp_path: Path) -> str:
    return LearningService(tmp_path).start_learning("Cloud Architecture")["subject_id"]


def test_research_persists_source_provenance_and_claim_quote(monkeypatch, tmp_path: Path):
    subject = _journey(tmp_path)
    payload = {
        "grounding": {"generic": [{
            "url": "https://docs.example.org/security",
            "title": "Security guidance",
            "snippets": ["Use least privilege for every workload.", "Review access regularly."],
        }]},
        "sources": {"https://docs.example.org/security": {
            "hostname": "docs.example.org",
            "age": ["2026-12-01"],
            "fetched_content_timestamp": 1798761600,
        }},
    }
    monkeypatch.setattr("aiplf.research.urlopen", lambda request, timeout: FakeResponse(payload))
    service = ResearchService(tmp_path, api_key="test-key")
    result = service.research(subject, "cloud security least privilege")
    assert result["status"] == "completed"
    assert result["sources_added"] == 1
    source_id = result["sources"][0]["source_id"]
    claim = service.record_claim_evidence(
        subject,
        "Cloud workloads should use least privilege.",
        source_id,
        "Use least privilege for every workload.",
        "supports",
        "The quoted sentence directly states the access principle.",
    )
    assert claim["status"] == "recorded"
    assert claim["review_status"] == "host_assessed_not_independently_verified"
    assert service.record_claim_evidence(
        subject, "Another claim", source_id, "A fabricated quote", "supports", "Reason"
    )["status"] == "quote_not_found"
    assert len(service.list_sources(subject)["sources"]) == 1\n    assert (tmp_path / subject / "RESEARCH_REGISTER.md").exists()\n    assert "No sources have been verified yet." in (tmp_path / subject / "SOURCE_REGISTER.md").read_text()
    evidence = json.loads((tmp_path / subject / "CLAIM_EVIDENCE.json").read_text())
    assert len(evidence) == 1


def test_research_requires_api_key(tmp_path: Path):
    subject = _journey(tmp_path)
    with pytest.raises(ResearchConfigurationError):
        ResearchService(tmp_path, api_key="").research(subject, "test query")


def test_research_validates_query_and_budget(tmp_path: Path):
    subject = _journey(tmp_path)
    service = ResearchService(tmp_path, api_key="test")
    with pytest.raises(ValueError):
        service.research(subject, "x" * 601)
    with pytest.raises(ValueError):
        service.research(subject, "valid", max_tokens=512)
