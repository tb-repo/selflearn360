# SelfLearn360

**Universal AI-Powered Learning Ecosystem**  
*Own Your Learning. Grow Without Limits.*

SelfLearn360 is an AI-agnostic learning orchestration platform built around the **AIPLF (AI Personal Learning Framework)**. It separates the learner's workflow and durable progress from the AI model, so learners can use compatible chat assistants and IDE agents without depending on a single provider's memory.

> **Current development: v0.7.0 — universal AI integration.** SelfLearn360 exposes its learning lifecycle through a local MCP server, configures supported developer clients, retrieves source-grounded research, preserves claim-to-source evidence, scores adaptive assessments and surfaces progress actions. It remains an early, single-user prototype rather than a hosted production service.

## SelfLearn360 architecture at a glance

The diagram shows how different AI experiences connect to the same learning workflow and learner record. Tool-enabled IDEs use the local MCP server for live operations; chat-only assistants use a user-mediated context-file round trip.

```mermaid
flowchart TB
    learner([Learner])

    subgraph hosts[AI experiences — bring your own assistant]
        ide[IDE agents<br/>VS Code · Kiro · Codex<br/>Cursor · Claude Code · Gemini CLI · Antigravity]
        chat[Chat assistants<br/>ChatGPT · Claude · Gemini]
        model[(Host AI model<br/>teaches and evaluates)]
    end

    subgraph adapters[Integration layer]
        mcp[MCP adapter<br/>local stdio server]
        files[Portable context bridge<br/>JSON export / import]
        rules[Project instructions<br/>steering and prompt assets]
    end

    subgraph core[SelfLearn360 learning orchestration]
        journey[Journey and learner profile]
        curriculum[Curriculum design<br/>and learner approval]
        learn[Teach · Practise · Evaluate<br/>Adapt · Reinforce]
        evidence[Research and evidence<br/>assessment · revision]
    end

    state[(Local learner workspace<br/>JSON and Markdown records)]

    learner --> ide
    learner --> chat
    ide <--> mcp
    chat <--> rules
    chat <--> files
    mcp <--> journey
    files -->|export context| state
    state -->|context snapshot| files
    files -->|reviewed import<br/>explicit learner approval| journey
    journey --> curriculum --> learn --> evidence
    evidence <--> state
    journey <--> state
    model <--> ide
    model <--> chat
    ide -. host model interaction .-> model
    chat -. host model interaction .-> model

    classDef host fill:#e8f1ff,stroke:#4779b8,color:#17365d
    classDef adapter fill:#e9f7ef,stroke:#4b9467,color:#174d2b
    classDef engine fill:#fff3df,stroke:#c28a35,color:#68450b
    classDef store fill:#f1eaff,stroke:#8665b5,color:#3d285f
    class ide,chat,model host
    class mcp,files,rules adapter
    class journey,curriculum,learn,evidence engine
    class state store
```

**Key distinction:** the host AI provides the conversational teaching experience. SelfLearn360 owns the canonical learning workflow and local learner state. MCP writes are live; file-based chatbot updates are queued and require explicit learner approval before supported changes are applied. The diagram represents the current local prototype, not a deployed hosted service.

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

## IDE and chatbot integrations

SelfLearn360 works with AI assistants you already use. Choose the integration supported by the exact product surface (IDE/CLI, desktop app or hosted chatbot). **MCP provides live tool access and durable writes; instructions and file exchange do not provide automatic synchronisation.**

### IDEs and coding assistants

| IDE / coding assistant | Integration path | Setup status |
|---|---|---|
| **VS Code + GitHub Copilot** | Native Copilot MCP configuration using the portable `mcpServers` format (`.mcp.json`) | Installer-supported. Workspace-root configuration availability depends on the Copilot harness/settings in your VS Code version; verify in the Copilot MCP management UI. |
| **Kiro** | `.kiro/settings/mcp.json`; optional steering at `.kiro/steering/aiplf-learning.md` | Installer-supported. |
| **OpenAI Codex** | `.codex/config.toml`; project instructions in `AGENTS.md` | Installer-supported. |
| **Cursor** | `.cursor/mcp.json`; project rules in `.cursor/rules/aiplf-learning.mdc` | Installer-supported. |
| **Claude Code** | Workspace `.mcp.json`; project guidance in `CLAUDE.md` | Installer-supported. |
| **Gemini CLI** | `.gemini/settings.json`; project guidance in `GEMINI.md` | Installer-supported. |
| **Google Antigravity** | Local stdio MCP in `.agents/mcp_config.json` or Antigravity MCP settings | Manual configuration. The SelfLearn360 installer does not yet configure Antigravity. |

Install the MCP configuration for supported clients from the repository root:

```bash
selflearn360 install-mcp --target . --client all
```

The installer supports Claude Code, Cursor, Gemini CLI, native GitHub Copilot, Kiro and OpenAI Codex. It creates project-scoped configuration and uses the active Python environment; it does not install Python or SelfLearn360 into another environment. Review generated paths before sharing configuration files.

For Antigravity, install SelfLearn360 in the Python environment available to Antigravity, then add the following server entry to workspace `.agents/mcp_config.json` (or use Antigravity's MCP configuration UI). Preserve existing `mcpServers` entries and replace the example paths:

```json
{
  "mcpServers": {
    "selflearn360": {
      "command": "C:\\path\\to\\selflearn360\\.venv\\Scripts\\python.exe",
      "args": ["-m", "aiplf.mcp_server"],
      "env": {
        "AIPLF_WORKSPACE": "C:\\path\\to\\selflearn360\\.selflearn360\\subjects"
      }
    }
  }
}
```

Restart/reload the IDE and confirm that `selflearn360` is connected and its tools are listed. A configuration file alone does not prove a successful MCP connection.

### Chatbots and hosted AI assistants

| Chatbot / product surface | Integration path | What to expect |
|---|---|---|
| **ChatGPT desktop app** | Codex MCP configuration (`.codex/config.toml`) | Local MCP integration when the desktop app is configured to use the Codex MCP setup. |
| **ChatGPT web** | Hosted MCP connector / app integration | The local stdio installer does not configure ChatGPT web. SelfLearn360 does not currently provide a hosted public MCP endpoint; hosted deployment/connector setup is a separate requirement. |
| **ChatGPT Projects** | Project instructions + uploaded framework files + learner-context export/import | Guided learning in the Project. Use file exchange for reviewed progress updates; instructions and uploaded files alone do not write to the local workspace. |
| **Claude chat / Claude Projects** | Project instructions + project knowledge files + learner-context export/import | Instruction-led learning with manual progress synchronisation. Separate from Claude Code, which supports live MCP through the installer. |
| **Gemini chat / Gems** | Gem instructions + knowledge files + learner-context export/import | Instruction-led learning with manual progress synchronisation. Separate from Gemini CLI, which supports live MCP through the installer. |

For chat-only assistants, export learner context, provide it with the portable assistant instructions, then import and review the returned package:

```bash
selflearn360 context-export <subject-id>
# Provide the exported JSON and integrations/templates/PORTABLE_ASSISTANT_INSTRUCTIONS.md to the chatbot.
selflearn360 context-import <subject-id> --input updated-context.json
selflearn360 context-imports <subject-id>
selflearn360 context-apply <subject-id> <import-id> --approve
```

The final `--approve` is required before supported updates are applied. This is a user-mediated round trip, not live synchronisation.

### Integration guides and official client references

- [MCP client configuration and verification](docs/MCP_CLIENT_CONFIGURATION.md)
- [Platform-specific IDE and chatbot instructions](docs/PLATFORM_INTEGRATIONS.md)
- [Universal AI integration architecture and capability model](docs/UNIVERSAL_AI_INTEGRATION.md)
- [Portable assistant instructions](integrations/templates/PORTABLE_ASSISTANT_INSTRUCTIONS.md)
- [VS Code / GitHub Copilot MCP configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)
- [Kiro MCP configuration](https://kiro.dev/docs/mcp/configuration/)
- [Google Antigravity MCP configuration](https://antigravity.google/docs/mcp)

**Compatibility note:** product names do not guarantee identical capabilities across IDE, CLI, desktop and web versions. Confirm MCP support and tool invocation in the exact client version you use. See the detailed guides for configuration scope, security and known limitations.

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
