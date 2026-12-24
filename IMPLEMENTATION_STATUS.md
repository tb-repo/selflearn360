# Implementation status — SelfLearn360 v0.7.0 development

SelfLearn360 is the product identity; AIPLF is its underlying learning framework.

## Delivered in v0.7.0 development branch

### Universal integration contracts
- Provider-neutral integration architecture for MCP, native connectors, project instructions, file exchange and optional customer-managed APIs.
- Versioned JSON Schemas for adapter capability manifests and portable learner context packages.
- Portable assistant instructions for chat-only AI hosts, with explicit no-tool/no-sync behaviour.

### Executable MCP integration
- `get_integration_capabilities` returns the local MCP adapter's capability manifest and live state mode.
- `export_learner_context` exports learner profile, curriculum, progress, recent sessions, assessments, research provenance and revision records.
- `import_learner_context` validates package version, journey identity, timestamp, synchronisation mode, size and update structure; duplicate packages are detected.
- `list_context_imports` exposes pending imports.
- `apply_context_import` requires explicit learner approval and supports session records, retrieval-practice outcomes and rubric-based assessment records.
- CLI file bridge: `context-export`, `context-import`, `context-imports` and explicit `context-apply --approve` for chat-only assistants without MCP.
- JSON Schema validation tests cover both versioned integration contracts.
- Imported content is treated as untrusted host output. It cannot silently replace curriculum or directly override competency records.

### Tests added
- Unit tests for capability manifest, context export/import, duplicate detection, journey/schema validation, review gating and application.
- In-process MCP protocol tests cover capability discovery, export, import and learner-approved application.

## Delivered in 0.6.0
- Brave Search LLM Context retrieval and source provenance.
- Claim-to-source evidence ledger with exact quote-presence validation and host-assessed semantic status.
- Adaptive assessment, progress dashboard and spaced revision integration.
- In-process MCP client tests and MCP Inspector CLI checks configured in CI.

## Delivered in 0.5.0
- Project-scoped native MCP configuration installer for Claude Code, Cursor, Gemini CLI, native GitHub Copilot, Kiro and OpenAI Codex.

## Verification status
- The v0.7.0 branch has not yet produced a confirmed green CI run.
- Previous v0.6.0 and initial v0.7.0 Actions runs were reported as failures by GitHub; the connected job-list endpoint returned no job details, so the failing step is not yet established.
- No local test execution is claimed.
- Commercial host UI integration has not been manually verified across product versions.

## Current limitations
- MCP is the only implemented live/stateful adapter in this branch.
- Non-MCP chatbots use portable context round-tripping; this is not live synchronisation.
- Native connectors for individual hosted AI products, adapter plug-in loading and conformance harnesses for multiple transports remain future implementation.
- Context import application is an explicit batch operation; crash-safe exactly-once processing and concurrent-write locking are not yet implemented.
- Local workspace remains single-user. Hosted identity, OAuth, tenant isolation, TLS, audit, rate limiting, backup/restore and deployment hardening are not implemented.
- Research requires an optional customer-owned provider key. Retrieval is not fact verification.
- Host-supplied scores and assessment declarations are not independently verified.
- Baseline safety checks are defence-in-depth, not a high-assurance security boundary.

Do not expose the HTTP transport publicly or rely on this prototype as the sole control for high-risk learning.
