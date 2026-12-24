# Changelog

## 0.7.0 — Universal AI integration (in development)
- Defined provider-neutral integration architecture and capability tiers for MCP, native connectors, instructions, file exchange and customer-managed APIs.
- Added versioned JSON Schemas for adapter capability manifests and portable learner context packages.
- Added portable assistant instructions for chat-only AI hosts.
- Added MCP capability discovery and portable learner context export/import.
- Added review-gated import queue, duplicate package detection and explicit learner-approved application for session, retrieval-practice and assessment updates.
- Added CLI file bridge for chat-only assistants without MCP.
- Added JSON Schema conformance tests for capability and learner-context contracts.
- Added integration service and MCP protocol tests; CI validation is pending.

## 0.6.0 — Research, evidence, adaptive assessment and protocol validation
- Added Brave Search LLM Context integration with environment-only API key, source IDs, URLs, retrieval metadata and extracted snippets.
- Added claim-to-source evidence records with deterministic exact-quote presence checks and explicit host-assessed status.
- Added item-level adaptive assessment with deterministic scoring thresholds, weakest-item selection and next-step recommendations.
- Added learning dashboard for saved progress, research provenance and due revision.
- Added six MCP tools and a research resource.
- Added in-process MCP client protocol tests and MCP Inspector CLI checks in CI.
- Preserved manually curated SOURCE_REGISTER.md; automated research writes RESEARCH_REGISTER.md.
- Documented provider setup, evidence boundaries and client verification limitations.

## 0.5.0 — Native MCP client configuration
- Added project-scoped installer for Claude Code, Cursor, Gemini CLI, native GitHub Copilot, Kiro and OpenAI Codex.
- Merges JSON/TOML settings, preserves unrelated entries and requires --force for conflicts.
- Adds a gitignored learner-data directory and client setup documentation.

## 0.4.0 — MCP orchestration foundation
- Added local MCP server, deterministic workflow service, curriculum approval, evidence recording and spaced revision.
- Added local Markdown/JSON persistence and loopback-only Streamable HTTP development transport.

## 0.3.0 — Universal steering and platform integrations
- Added native IDE steering installer and chat setup assets.

## 0.2.0 — Initial executable foundation
- Introduced Python CLI, provider-neutral LiteLLM adapter, Markdown workspace, baseline safety gate and tests.
