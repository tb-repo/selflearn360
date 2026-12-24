# Implementation status — SelfLearn360 0.6.0

SelfLearn360 is the product identity; AIPLF is its underlying learning framework.

## Delivered in 0.6.0

### MCP protocol validation
- In-process MCP client test using the official Python SDK: lists tools, starts a journey and reads the dashboard.
- CI uses the official MCP Inspector CLI to list tools from stdio and invoke a read-only tool.
- Commercial host UI verification remains specific to product, account tier and version.

### Research and provenance
- Brave Search LLM Context integration using `BRAVE_SEARCH_API_KEY`.
- Source IDs, URLs, domains, date/fetch metadata, retrieval timestamps and snippets persisted in `RESEARCH_SOURCES.json`.
- Machine-generated `RESEARCH_REGISTER.md`; manually curated `SOURCE_REGISTER.md` is preserved.
- Claim evidence in `CLAIM_EVIDENCE.json`, with exact quote-presence validation and explicit host-assessed status.

### Adaptive assessment and progress
- 1–50 rubric-scored assessment items with learner response and evidence requirements.
- Thresholds: below 60 introduced; 60–79.99 practised; 80–89.99 demonstrated; 90+ mastered only when independent performance and retention are also declared.
- Lowest-scoring item selection and adaptive next-step recommendations.
- Assessment attempts persisted to `ASSESSMENTS.json` and summarised in `PROGRESS.md`.
- Dashboard summarises curriculum approval, sessions, assessments, recorded mastery, sources, claim evidence and due revision.

## Delivered in 0.5.0
- Project-scoped MCP installer for Claude Code, Cursor, Gemini CLI, native GitHub Copilot, Kiro and OpenAI Codex.
- Safe JSON/TOML merging, conflict handling and gitignored local learner-data directory.

## Delivered in 0.4.0
- Local MCP server, deterministic orchestration, curriculum approval, session/competency evidence and spaced revision.
- Local Markdown/JSON learner-state persistence; loopback-only Streamable HTTP development transport.

## Verification status
- CI runs Python 3.11 and 3.12.
- Unit tests cover research source persistence, exact quote matching, assessment thresholds, dashboard outputs and workflow rules.
- In-process MCP client tests validate tool discovery and invocation.
- MCP Inspector CLI is configured to validate stdio tool listing (including strict schema portability) and read-only tool invocation. The current PR's GitHub Actions run has not been returned by the repository connector, so no v0.6.0 CI pass is claimed.
- CI mocks the Brave provider; a real research request requires a user-supplied API key.
- No commercial host UI has been manually tested in every supported product/version.

## Evidence boundaries and limitations
- Source retrieval is not fact verification. Exact quote presence is checked; semantic support is host-assessed and not independently verified.
- Assessment scores and independence/retention declarations are supplied by the host. SelfLearn360 calculates thresholds but does not independently observe learner performance.
- Dashboard is request-driven and surfaces due items; no background notification worker exists.
- Brave is the first integrated provider; no provider failover exists.
- Local workspace remains single-user; concurrent-write locking, hosted identity, OAuth, tenant isolation, TLS, audit and backup/restore are not implemented.
- Baseline safety checks are not a comprehensive classifier or high-assurance security boundary.

SelfLearn360 0.6.0 remains a local orchestration prototype. Do not expose its HTTP transport publicly or rely on it as the sole control for high-risk learning.
