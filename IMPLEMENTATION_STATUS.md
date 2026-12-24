# Implementation status — SelfLearn360 0.4.0

SelfLearn360 is the product identity; AIPLF (AI Personal Learning Framework) is its underlying learning framework.

## Delivered in 0.4.0
- Local MCP server using the official MCP Python SDK.
- MCP tools for starting/resuming journeys, listing journeys, reading state, saving curriculum drafts, explicit curriculum approval, session recording, competency evidence, retrieval scheduling and revision queue retrieval.
- Deterministic orchestration service separated from the model provider.
- Mastery gate requiring independent performance and a passed retention check.
- Local Markdown/JSON learner-state persistence.
- Loopback-only Streamable HTTP development transport; stdio remains the default.
- Automated tests for journey idempotency, curriculum approval, evidence handling, mastery validation, revision scheduling and blocked requests.

## Previously delivered
- Python CLI and LiteLLM adapter.
- AIPLF learning and safety policy.
- Universal steering installer for Codex, Claude Code, Gemini CLI, GitHub Copilot, Cursor and Kiro.
- Chat setup assets for ChatGPT Projects, Claude Projects and Gemini Gems.

## Not yet delivered
- Hosted authenticated MCP endpoint with OAuth, TLS, tenant isolation and deployment hardening.
- Multi-user identity and isolated learner profiles.
- Conflict-safe concurrent writes, database-backed state, backups and restore.
- Automated trusted-source research, retrieval connectors and claim-level citation verification.
- Independent moderation/classification and post-generation safety validation.
- Provider capability negotiation and cross-provider quality/safety benchmark.
- Browser-based learner dashboard.
- Automated notifications or background scheduling for due revisions.

## Verification status
- v0.3.0 source archive passed 13 tests before publication.
- GitHub Actions run [51543284720](https://github.com/tb-repo/selflearn360/actions/runs/51543284720) passed on Python 3.11 and 3.12: **21 tests passed on each version**.
- MCP protocol compatibility should be checked with the MCP Inspector and each target host.
- Live model-provider calls are not required by the MCP server and have not been used to validate host-side teaching quality.
- The official MCP SDK v2 requires Python 3.11 or newer.

## Maturity and safety
SelfLearn360 0.4.0 is an MCP-enabled local orchestration prototype, not a production multi-user platform. The baseline safety gate is defence-in-depth, not a comprehensive classifier or high-assurance security boundary. Do not expose the local HTTP server publicly. Remote deployment requires authentication, tenant isolation, TLS, audit logging, rate limits, backups, security testing and operational controls.
