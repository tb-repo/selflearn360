import json
from pathlib import Path

import pytest
from jsonschema import ValidationError, validate

from aiplf.integration import ContextExchangeService, capability_manifest
from aiplf.orchestration import LearningService

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "integrations" / "schemas"


def _schema(name: str):
    return json.loads((SCHEMAS / name).read_text(encoding="utf-8"))


def test_capability_manifest_matches_versioned_schema():
    manifest = capability_manifest()
    validate(instance=manifest, schema=_schema("integration-capability-manifest.v1.schema.json"))


def test_exported_context_matches_versioned_schema(tmp_path: Path):
    subject = LearningService(tmp_path).start_learning("Schema Contract")["subject_id"]
    package = ContextExchangeService(tmp_path).export_context(subject)["package"]
    validate(instance=package, schema=_schema("learner-context-package.v1.schema.json"))


def test_context_schema_rejects_unsupported_update_type(tmp_path: Path):
    subject = LearningService(tmp_path).start_learning("Schema Invalid")["subject_id"]
    package = ContextExchangeService(tmp_path).export_context(subject)["package"]
    package["proposed_updates"] = [{"type": "overwrite_curriculum", "content": "unsafe"}]
    with pytest.raises(ValidationError):
        validate(instance=package, schema=_schema("learner-context-package.v1.schema.json"))
