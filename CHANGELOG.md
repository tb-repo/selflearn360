# Changelog

## 0.5.0 — Native MCP client configuration
- Added a project-scoped installer for Claude Code, Cursor, Gemini CLI, native GitHub Copilot, Kiro and OpenAI Codex.
- Merges existing JSON/TOML settings and preserves unrelated server entries.
- Requires explicit --force to replace a conflicting SelfLearn360 entry.
- Adds a gitignored local learner-data directory by default.
- Documents client-specific setup, connection verification and ChatGPT web limitations.

## 0.4.0 — MCP orchestration foundation
- Added a local MCP server using the official MCP Python SDK.
- Exposed tools to create/resume journeys, read state, save/approve curricula, record sessions and competency evidence, and schedule retrieval practice.
- Added deterministic orchestration service with approval and mastery gates.
- Added local revision queue and orchestration tests.
- Added MCP setup, host workflow, transport and security documentation.
- Upgraded minimum Python version to 3.11 for the current MCP SDK.

## 0.3.0 — Universal steering and platform integrations
- Added canonical Universal Learning Steering policy.
- Added installer for Codex, Claude Code, Gemini CLI, GitHub Copilot, Cursor and AWS Kiro.
- Added chat setup assets for ChatGPT Projects, Claude Projects and Gemini Gems.
- Preserved existing steering files by default; explicit --force required to overwrite.
- Added installer tests and platform integration documentation.

## 0.2.0 — Initial executable foundation
- Introduced Python CLI and provider-neutral LiteLLM adapter.
- Added Markdown subject workspace and append-only session transcripts.
- Added baseline safety gate and shared learning policy.
- Added architecture and quality/safety specifications.
- Added automated workspace and safety tests.
