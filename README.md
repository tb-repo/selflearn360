# SelfLearn360

**Universal AI-Powered Learning Ecosystem**  
*Own Your Learning. Grow Without Limits.*

SelfLearn360 is an AI-agnostic learning orchestration platform built around the **AIPLF (AI Personal Learning Framework)**. It separates the learner's workflow and durable progress from the AI model, so learners can use compatible chat assistants and IDE agents without depending on a single provider's memory.

> **Current development: v0.7.0 — universal AI integration.** SelfLearn360 exposes its learning lifecycle through a local MCP server, configures supported developer clients, retrieves source-grounded research, preserves claim-to-source evidence, scores adaptive assessments and surfaces progress actions. It remains an early, single-user prototype rather than a hosted production service.

## What is available

- MCP orchestration for learning journeys, curriculum approval, sessions, competency, revision and learner state.
- In-process MCP protocol tests using the official Python SDK and MCP Inspector CLI checks in CI.
- Brave Search LLM Context retrieval with local source IDs, URLs, retrieval timestamps, domains and extracted snippets.
- Claim-level evidence ledger with exact-quote presence checks and explicit host-assessed support labels.
- Adaptive assessment with item-level evidence, deterministic score thresholds and recommended next steps.
- Learning dashboard for saved progress, research provenance and due revision.
- Native MCP configuration installer for Claude Code, Cursor, Gemini CLI, native GitHub Copilot, Kiro and OpenAI Codex.
- Portable Markdown/JSON learner records; the host AI supplies the teaching model.
- Universal integration architecture with explicit capability manifests and synchronisation modes.
- Versioned portable learner-context export/import for chat-only assistants and other hosts.
- Review-gated imports with duplicate detection; external host output never silently overwrites canonical learner state.

## Quick start

Requirements: Python 3.11+, a compatible MCP host, and an optional Brave Search API key for automated research.

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -e ".[test]"
selflearn360 install-mcp --target . --client all
```

Restart/reload the client and verify that the MCP server and tools are available. See [MCP client configuration](MCP_CLIENT_CONFIGURATION.md).

### Enable research (optional)

Set `BRAVE_SEARCH_API_KEY` in the environment inherited by the MCP server process. You can copy `.env.example` to the gitignored local `.env` file and fill the key, or set it in PowerShell:

```powershell
$env:BRAVE_SEARCH_API_KEY = "<your-key>"
```

Restart the AI client after setting it. Never commit the key or put it in learner records or MCP configuration. Details: [Research and assessment](docs/RESEARCH_AND_ASSESSMENT.md).

### Validate the MCP protocol

```bash
npx -y @modelcontextprotocol/inspector --cli python -m aiplf.mcp_server --method tools/list --format json
npx -y @modelcontextprotocol/inspector --cli python -m aiplf.mcp_server --method tools/call --tool-name list_learning_journeys --format json
```

### Chat-only AI assistants (file-based bridge)

For an assistant without MCP or a native connector, use the portable file exchange workflow:

```bash
selflearn360 context-export <subject-id>
# Attach the exported file path printed by the command and integrations/templates/PORTABLE_ASSISTANT_INSTRUCTIONS.md to the AI chat.
# Ask the assistant to return an updated JSON context package.
selflearn360 context-import <subject-id> --input updated-context.json
selflearn360 context-imports <subject-id>
selflearn360 context-apply <subject-id> <import-id> --approve
```

The `--approve` flag is an explicit learner approval gate. Without it, no imported updates are applied. This is manual round-trip synchronisation, not a live connection.

## MCP tools

Core learning:
- `start_learning_journey`, `list_learning_journeys`, `get_learning_state`
- `save_curriculum_draft`, `approve_curriculum`
- `record_learning_session`, `record_competency_assessment`
- `record_retrieval_practice`, `get_revision_queue`

Research and progress:
- `research_learning_topic`, `list_research_sources`, `get_research_source`
- `record_claim_evidence`, `record_adaptive_assessment`, `get_learning_dashboard`
- `get_integration_capabilities`, `export_learner_context`, `import_learner_context`, `list_context_imports`, `apply_context_import`

Resources:
- `selflearn360://framework/policy`
- `selflearn360://framework/workflow`
- `selflearn360://journeys/{subject_id}`
- `selflearn360://research/{subject_id}`

For non-MCP chat assistants, call `export_learner_context` and provide the resulting package together with [portable assistant instructions](integrations/templates/PORTABLE_ASSISTANT_INSTRUCTIONS.md). After the learning session, return a package through `import_learner_context`; inspect it with `list_context_imports`, then explicitly approve with `apply_context_import`. This is round-trip synchronisation, not a live connection.

## Evidence boundaries

- Research retrieval is not fact verification.
- Exact quote presence is checked against stored snippets; semantic claim support is host-assessed and not independently verified.
- Assessment scores and independence/retention flags are supplied by the connected host. SelfLearn360 calculates thresholds but does not independently observe learner performance.
- Dashboard is request-driven; it surfaces due work but does not send notifications.
- The baseline safety gate is defence-in-depth, not a comprehensive classifier or high-assurance security boundary.

## Known limitations

Single-user local workspace; runtime adapters beyond MCP and portable file exchange, no multi-tenant identity, concurrent-write locking, hosted OAuth/TLS endpoint, audit service, backup/restore, research-provider failover, independent moderation, provider-parity benchmark, browser dashboard or background notification worker. ChatGPT web requires a hosted/plugin MCP workflow; the local installer configures local developer clients only.

Do not expose the HTTP server publicly or use this prototype as the sole control for high-risk learning. See [quality and safety](docs/QUALITY_AND_SAFETY.md).

## Validation

```bash
pytest -q
```

CI tests Python 3.11, 3.12, 3.13 and 3.14, including in-process MCP protocol tests and MCP Inspector stdio tool-list/tool-call checks.

## License

MIT. See [LICENSE](LICENSE).
