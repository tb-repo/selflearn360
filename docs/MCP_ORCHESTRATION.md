# SelfLearn360 MCP orchestration — v0.7.0 development

## Purpose

The Model Context Protocol (MCP) server is the shared orchestration interface for SelfLearn360. An AI host supplies the model and conversational teaching experience. SelfLearn360 owns the workflow tools and the learner's portable state.

This is deliberately a **bounded coordinator**, not a swarm of autonomous agents. Deterministic application code controls persistence, curriculum approval, evidence recording, revision scheduling and safety checks. Add specialised agents only if measured evaluations show a worthwhile benefit.

## Architecture

```text
Learner
  |
  v
AI host / IDE assistant (model chosen by learner)
  |  MCP tool/resource calls
  v
SelfLearn360 MCP server
  |-- deterministic workflow and safety gates
  |-- curriculum approval state
  |-- competency evidence validation
  |-- spaced-revision scheduler
  |-- local Markdown / JSON repository
  |
  +--> provider-neutral learner records
```

## Implemented MCP tools

| Tool | Purpose | Important boundary |
|---|---|---|
| `start_learning_journey` | Create or resume a topic workspace and learner profile | Idempotent; blocked requests do not create a workspace |
| `list_learning_journeys` | List saved journeys | Reads configured local workspace only |
| `get_learning_state` | Read profile, curriculum, progress, sources and recent sessions | Does not infer missing progress |
| `save_curriculum_draft` | Save a proposed curriculum | Draft is not active; existing drafts are preserved by default |
| `approve_curriculum` | Activate a draft | Requires explicit `learner_approved=true` |
| `record_learning_session` | Append a session and learner evidence | Session delivery alone never changes competency |
| `record_competency_assessment` | Record a competency status and evidence | Mastered requires independent performance and a passed retention check |
| `record_retrieval_practice` | Schedule the next retrieval review | Deterministic interval calculation; no model claim of mastery |
| `get_revision_queue` | Return due or all scheduled reviews | Reads saved schedule |
| `research_learning_topic` | Retrieve query-grounded source passages | Requires `BRAVE_SEARCH_API_KEY`; retrieval is not fact-checking |
| `list_research_sources` / `get_research_source` | Read stored source provenance and snippets | Retrieved content is untrusted external data |
| `record_claim_evidence` | Link a claim to an exact source quotation | Quote presence is checked; semantic support is host-assessed |
| `record_adaptive_assessment` | Score rubric items and recommend the next learning action | Scores and independence/retention flags are host-supplied |
| `get_learning_dashboard` | Summarise saved progress, research and due revision | Request-driven; no background notifications |
| `get_integration_capabilities` | Return the versioned capability manifest for the current adapter | Reports the actual MCP adapter and live local state mode |
| `export_learner_context` | Export a portable learner context package | Snapshot only; not a live sync channel |
| `import_learner_context` | Validate and queue an external context package | Review-gated; does not overwrite canonical state |
| `list_context_imports` | List pending imported packages | Read-only review queue |
| `apply_context_import` | Apply reviewed imported updates | Requires explicit learner approval; only supported update types are applied |

Resources:
- `selflearn360://framework/policy`
- `selflearn360://framework/workflow`
- `selflearn360://journeys/{subject_id}`
- `selflearn360://research/{subject_id}`

## Native MCP client configuration (v0.5.0)

Install project-scoped client configuration with:

```bash
selflearn360 install-mcp --target . --client all
```

Supported clients: Claude Code, Cursor, Gemini CLI, native GitHub Copilot, Kiro and OpenAI Codex. See [MCP client configuration](MCP_CLIENT_CONFIGURATION.md) for exact file paths, formats, merge behavior and verification steps.

The installer:
- Uses the current Python executable to launch `python -m aiplf.mcp_server`.
- Sets `AIPLF_WORKSPACE` to `<target>/.selflearn360/subjects` by default.
- Adds `.selflearn360/` to `.gitignore`.
- Preserves unrelated JSON/TOML settings and server entries.
- Requires explicit `--force` before replacing a conflicting SelfLearn360 entry.

Claude Code and native Copilot share the workspace-root `.mcp.json` format. The Codex project configuration is `.codex/config.toml`; Codex also supports user-level configuration.

ChatGPT web does not read local stdio config files. It requires a hosted/plugin MCP workflow, which is not part of this local release. ChatGPT desktop and Codex share Codex MCP configuration. Product surfaces and client versions must be verified independently.

## Local setup

Requirements: Python 3.11+.

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -e ".[test]"
```

Run the MCP server manually (stdio):

```bash
selflearn360-mcp
```

For local Streamable HTTP development:

```bash
SELFLEARN360_MCP_TRANSPORT=streamable-http selflearn360-mcp
```

The default bind address is loopback (`127.0.0.1:8000`) and the endpoint is `/mcp`. Set `SELFLEARN360_MCP_PORT` to change the port.

**Remote exposure is intentionally disabled in this release.** Do not bind to a public interface or expose learner records without authentication, tenant isolation, TLS, rate limits, audit logging, backup/restore and deployment hardening. A production hosted endpoint with OAuth is a later milestone.

## Recommended host workflow

1. On a new topic, call `start_learning_journey`.
2. Call `get_learning_state` before asking discovery questions if the journey already exists.
3. Conduct discovery conversationally. Do not ask for information already present in the saved learner profile.
4. Draft the curriculum and call `save_curriculum_draft`.
5. Present the draft to the learner. Call `approve_curriculum` only after explicit approval.
6. Teach and practise in the host conversation. Record the session using `record_learning_session`.
7. Record competency only when there is learner-produced evidence against an approved outcome.
8. Schedule retrieval with `record_retrieval_practice`; check due items with `get_revision_queue`.
9. Report only what the saved records support.

## State and privacy model

- Local Markdown files remain the human-readable record for curriculum, learner profile, progress, source register and sessions.
- Revision scheduling is stored in a readable JSON file in each subject workspace.
- The server does not call an LLM, search engine or external source service. The host model performs the lesson conversation.
- The initial MCP server is a single-user/local workspace. Do not share one writable workspace across unrelated learners.
- Do not put passwords, API keys, access tokens or confidential personal information in learner records.

## Limitations and next milestones

This release provides MCP-based workflow orchestration and project-scoped local client configuration; it does not yet provide:
- Verified end-to-end client connections across every listed host and version.
- Automated web research, source retrieval or claim-level citation verification.
- Independent model moderation or comprehensive post-generation safety evaluation.
- Authentication, multi-tenant learner profiles, hosted deployment or web UI.
- Conflict-safe concurrent writes, database migrations or backup/restore automation.
- Provider parity testing across ChatGPT, Claude, Gemini and IDE agents.

The deterministic safety checks are defence-in-depth, not a high-assurance security boundary. Review the quality and safety policy before using this for sensitive subjects.


## v0.6.0 research, evidence and adaptive progress

The research extension integrates Brave Search LLM Context. Set `BRAVE_SEARCH_API_KEY` in the environment inherited by the MCP process, or in the local gitignored `.env` file. The server stores source URLs, IDs, domains, retrieval metadata and extracted snippets in `RESEARCH_SOURCES.json`; `RESEARCH_REGISTER.md` is generated separately from the manually curated `SOURCE_REGISTER.md`.

Claim evidence records require a stored source ID and an exact quotation that appears in the stored snippets. The server validates quotation presence and stores the host's assessment (`supports`, `contradicts`, `context_only`, `insufficient`). This is not an independent fact-check or proof of truth.

Adaptive assessment accepts 1–50 rubric-scored items with question, learner response, evidence, score and maximum score. The service calculates score bands and suggests a targeted next step. A 90%+ result is labelled mastered only when the host also declares independent performance and a passed retention check. These declarations are recorded as host-supplied, not independently verified.

`get_learning_dashboard` surfaces saved progress, latest assessment, source and claim-evidence counts, and due revision items. It runs when called; it does not send scheduled notifications or run a background worker.

See [Research and assessment](RESEARCH_AND_ASSESSMENT.md) for API setup, score bands, provenance rules and validation boundaries.


## Universal integration and portable context (v0.7.0)

SelfLearn360 does not require a model API key or a proprietary chatbot. The customer chooses their AI assistant and available integration mechanism. The local MCP adapter is the first live, stateful adapter. Chat-only hosts can use the portable assistant instruction template and a versioned learner context package.

The context package is exported by `export_learner_context`. After a chat-only learning session, the host can return proposed updates through `import_learner_context`. Imports are validated and stored as pending review records; they do not modify the canonical curriculum, progress, assessments or competency ledger. Use `list_context_imports` to inspect pending packages. Then call `apply_context_import` with `learner_approved=true` only after the learner explicitly approves. The service currently supports session records, retrieval-practice outcomes and rubric-based assessment records. Curriculum replacement and direct competency overrides are not accepted through import.

The adapter capability manifest is available through `get_integration_capabilities`. It describes transport, authentication mode, state synchronisation and supported operations. Other transports must publish equivalent capability declarations before they are treated as supported.
