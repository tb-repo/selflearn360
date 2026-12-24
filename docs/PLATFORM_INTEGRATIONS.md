# SelfLearn360 — IDE and AI chat integrations

SelfLearn360 uses one canonical learning policy and generates native steering files for supported IDE agents. Its local MCP server adds durable learner workflow tools to compatible developer clients.

## MCP client configuration

Install the SelfLearn360 MCP server entry into project-scoped client configuration:

```bash
selflearn360 install-mcp --target . --client all
```

Supported configuration destinations:

| Client | Configuration file |
|---|---|
| Claude Code | `.mcp.json` |
| Cursor | `.cursor/mcp.json` |
| Gemini CLI | `.gemini/settings.json` |
| GitHub Copilot (native harness) | `.mcp.json` |
| Kiro | `.kiro/settings/mcp.json` |
| OpenAI Codex CLI / ChatGPT desktop app | `.codex/config.toml` |

Claude Code and native Copilot share the workspace-root `.mcp.json` file. The installer merges existing settings, preserves unrelated entries and requires `--force` to replace a conflicting SelfLearn360 entry. It uses the current Python executable and defaults learner data to the gitignored `.selflearn360/subjects` directory.

After installation, restart/reload the client and verify that the server is connected and its tools are visible. Configuration creation alone does not prove a successful MCP handshake.

See [MCP client configuration](MCP_CLIENT_CONFIGURATION.md) for detailed setup and verification.

### ChatGPT compatibility boundary

- ChatGPT desktop app and Codex share the Codex MCP configuration.
- ChatGPT web does not load local stdio configuration files. Its MCP integration uses hosted/plugin connections; this local installer does not host or publish SelfLearn360.
- ChatGPT Projects, Claude Projects and Gemini Gems are chat-only project experiences, not their coding/CLI clients. Follow the manual setup steps below; do not assume they can launch a local MCP process.

## IDE steering files

| Environment | Native instruction file generated |
|---|---|
| OpenAI Codex | `AGENTS.md` |
| Claude Code | `CLAUDE.md` importing `AGENTS.md` |
| Gemini CLI | `GEMINI.md` |
| GitHub Copilot | `.github/copilot-instructions.md` |
| Cursor | `.cursor/rules/aiplf-learning.mdc` |
| Kiro | `.kiro/steering/aiplf-learning.md` |

Install all supported steering files into a project/repository:

```bash
aiplf install-steering --target . --platform all
```

Install only one platform:

```bash
aiplf install-steering --target . --platform cursor
```

The steering installer preserves existing files by default. Use `--force` only after reviewing the files it would replace. The installer does not modify user-global IDE settings.

## ChatGPT

Use a ChatGPT Project as the persistent learning space:

1. Create a Project named `SelfLearn360 — Personal Learning`.
2. Open Project settings and paste the content of `integrations/chat/AIPLF_CHAT_INSTRUCTIONS.md` into Project instructions.
3. Upload `integrations/chat/AIPLF_STEERING_KNOWLEDGE.md` as a project file.
4. Start a chat with a topic, e.g. `Learn AWS Solution Architecture`.
5. For durable progress across sessions, use a supported connected tool/repository workflow or export updated Markdown records. Project instructions and uploaded files alone do not guarantee automatic writes to a local filesystem.

Official guide: https://help.openai.com/en/articles/10169521-projects-chatgpt

## Claude chat

Use a Claude Project where available:

1. Create a Project named `SelfLearn360 — Personal Learning`.
2. Add the contents of `AIPLF_CHAT_INSTRUCTIONS.md` to Project instructions.
3. Add `AIPLF_STEERING_KNOWLEDGE.md` to Project knowledge.
4. Start a new conversation by entering a topic.

Claude Code is different from Claude chat: use the MCP installer and generated `CLAUDE.md` in a repository.

## Gemini chat

Where Gems are available, create a Gem named `SelfLearn360 — Personal Learning`:

1. Paste `AIPLF_CHAT_INSTRUCTIONS.md` into the Gem instructions.
2. Upload `AIPLF_STEERING_KNOWLEDGE.md` as a knowledge file.
3. Save the Gem and start with a topic.

Gemini CLI is different from Gemini chat: use the MCP installer and generated `GEMINI.md` in a workspace.

Official guide: https://support.google.com/gemini/answer/15146780

## Important limitations

- Native instruction files steer an agent; they do not install Python, grant filesystem access, add web search, or guarantee tool invocation.
- MCP configuration makes the local server available to a compatible client; it does not install SelfLearn360 into another Python environment.
- Local stdio MCP processes run with the permissions of the client. Review and trust the configuration before enabling it.
- ChatGPT Projects, Claude Projects and Gemini Gems have product-specific instruction and knowledge mechanisms. Their file persistence, tools and limits differ.
- Cross-provider consistency means common workflows, record schemas, rubrics and acceptance tests—not identical prose or identical model reasoning.
- A prompt/rules file is not a security boundary. Enforce safety in the AIPLF runtime, tool permissions and output checks as well as model instructions.
- Test each exact product surface and version. Support in an IDE extension does not prove support in the vendor's consumer chat application.
