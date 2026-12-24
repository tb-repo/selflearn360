# SelfLearn360

**Universal AI-Powered Learning Ecosystem**  
*Own Your Learning. Grow Without Limits.*

SelfLearn360 is an AI-agnostic learning orchestration platform built around the **AIPLF (AI Personal Learning Framework)**. It separates the learner's workflow and durable progress from the AI model, so learners can use compatible chat assistants and IDE agents without depending on a single provider's memory.

> **Current release: 0.5.0 — native MCP client configuration.** SelfLearn360 exposes its learning lifecycle through a local MCP server and can now merge the server configuration into supported developer clients. It remains an early, single-user prototype rather than a hosted production service.

## What is available in v0.5.0

- **MCP server** exposing learning journey, curriculum, session, competency and revision tools to compatible AI hosts.
- **Deterministic workflow control** for creating/resuming journeys, saving curriculum drafts, requiring explicit approval, recording learner evidence and scheduling revision.
- **Portable learner state** in Markdown and JSON files under the configured workspace.
- **Provider-neutral architecture:** the MCP service does not call a model; the connected AI host supplies the model and teaches in the conversation.
- **Native MCP configuration installer** for Claude Code, Cursor, Gemini CLI, native GitHub Copilot, Kiro and OpenAI Codex.
- **Baseline safety checks** before creating or persisting learning records.
- Python CLI and LiteLLM provider adapter for the original standalone workflow.
- Universal IDE steering installer and chat setup assets.

## Architecture

The learner interacts with an AI host. The host calls SelfLearn360 MCP tools to manage state and workflow. SelfLearn360—not the model—controls curriculum approval, evidence recording, revision scheduling and persistence.

See [MCP orchestration](docs/MCP_ORCHESTRATION.md), [client configuration](docs/MCP_CLIENT_CONFIGURATION.md) and [architecture](docs/ARCHITECTURE.md).

## Quick start

### Requirements

- Python 3.11 or newer
- A compatible MCP host for the tool-based experience
- A model provider/account configured in the host; the MCP service itself does not need model credentials

### Install

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -e ".[test]"
```

### Configure a local MCP client

From the project root, merge SelfLearn360 into all supported project-level MCP configurations:

```bash
selflearn360 install-mcp --target . --client all
```

Or select clients explicitly:

```bash
selflearn360 install-mcp --target . --client cursor --client gemini
```

The installer uses the current Python executable and stores learner records under `.selflearn360/subjects` by default. That directory is added to `.gitignore`. Existing unrelated configuration is preserved. Conflicting SelfLearn360 entries require explicit `--force`.

Restart/reload the client and verify the server and tools are available. See [MCP client configuration](docs/MCP_CLIENT_CONFIGURATION.md).

### Start the MCP server manually

```bash
selflearn360-mcp
```

The default transport is stdio, intended for a local MCP host to launch as a subprocess. For a local Streamable HTTP development endpoint:

```bash
SELFLEARN360_MCP_TRANSPORT=streamable-http selflearn360-mcp
```

The server binds to `127.0.0.1:8000` by default. Remote binding is intentionally disabled until an authenticated deployment is implemented.

### Existing CLI workflow

```bash
aiplf start "AWS Solution Architecture"
aiplf chat aws-solution-architecture "I want to design secure and resilient AWS solutions."
aiplf design aws-solution-architecture
aiplf approve aws-solution-architecture
aiplf status aws-solution-architecture
```

## Design principles

1. **AI agnostic:** learning policy and learner records are independent of model providers.
2. **360-degree lifecycle:** Discover → Diagnose → Design → Approve → Teach → Practise → Evaluate → Adapt → Reinforce → Report.
3. **Evidence-based competency:** lesson delivery is not proof of mastery.
4. **Trusted knowledge:** authoritative sources and provenance are required for factual learning material.
5. **Safety by design:** do not enable cybercrime, unauthorised intrusion, terrorism, weapons development, exploitation of classified information or attacks on critical infrastructure. Safe educational, historical, legal, scientific-foundation, defensive and preventive learning remains in scope.
6. **Human approval:** learners approve curriculum scope before it becomes active.
7. **Portable state:** Markdown and JSON records remain readable outside SelfLearn360.

## MCP capabilities

- `start_learning_journey`
- `list_learning_journeys`
- `get_learning_state`
- `save_curriculum_draft`
- `approve_curriculum`
- `record_learning_session`
- `record_competency_assessment`
- `record_retrieval_practice`
- `get_revision_queue`

Resources:
- `selflearn360://framework/policy`
- `selflearn360://framework/workflow`
- `selflearn360://journeys/{subject_id}`

## Validation

```bash
pytest -q
```

The repository includes deterministic orchestration and MCP configuration tests. The MCP client connection and actual tool invocation should be verified in each target client; configuration-file creation alone is not proof of compatibility.

## Known limitations

- Single-user local workspace; no multi-tenant identity or concurrent-write locking.
- No hosted endpoint, OAuth/authentication, TLS deployment, tenant isolation, audit service or backup/restore workflow.
- No automated web research, source retrieval or claim-level citation verification.
- Baseline pattern-based safety checks are not a comprehensive classifier or high-assurance security boundary.
- No independent post-generation moderation or provider-parity evaluation.
- ChatGPT web does not load local stdio configuration; its MCP connection requires a hosted/plugin workflow. ChatGPT desktop/Codex and developer clients have different setup paths.
- Product capabilities and configuration behavior depend on the specific client, plan and version.

Do not expose the HTTP server publicly or use this prototype as the sole control for high-risk learning. See [quality and safety](docs/QUALITY_AND_SAFETY.md).

## License

MIT. See [LICENSE](LICENSE).
