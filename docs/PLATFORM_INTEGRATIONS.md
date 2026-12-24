# SelfLearn360 — IDE and AI chat integrations

SelfLearn360 uses one canonical learning policy and generates native steering files for supported IDE agents. Chat-only products use a one-time Project/Gem/Project-instructions setup because they do not automatically load a local repository's instruction files.

## IDE and coding-agent support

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

The installer preserves existing files by default. Use `--force` only after reviewing the files it would replace. Back up or commit your repository before forcing an overwrite. The installer does not modify user-global IDE settings.

## ChatGPT

Use a ChatGPT Project as the persistent learning space:

1. Create a Project named `SelfLearn360 — Personal Learning`.
2. Open Project settings and paste the content of `integrations/chat/AIPLF_CHAT_INSTRUCTIONS.md` into Project instructions.
3. Upload `integrations/chat/AIPLF_STEERING_KNOWLEDGE.md` as a project file.
4. Start a chat with a topic, e.g. `Learn AWS Solution Architecture`.
5. For durable progress across sessions, use a connected file/repository workflow or ask the agent to export updated Markdown records. Project instructions and uploaded files alone do not guarantee automatic writes to a local filesystem.

Official guide: https://help.openai.com/en/articles/10169521-projects-in-chatgpt

## Claude chat

Use a Claude Project where available:

1. Create a Project named `SelfLearn360 — Personal Learning`.
2. Add the contents of `AIPLF_CHAT_INSTRUCTIONS.md` to Project instructions.
3. Add `AIPLF_STEERING_KNOWLEDGE.md` to Project knowledge.
4. Start a new conversation by entering a topic.

Claude Code is different from Claude chat: use the generated `CLAUDE.md` in a repository. Verify current Project features and account availability in Anthropic's documentation before rollout.

## Gemini chat

Where Gems are available, create a Gem named `SelfLearn360 — Personal Learning`:

1. Paste `AIPLF_CHAT_INSTRUCTIONS.md` into the Gem instructions.
2. Upload `AIPLF_STEERING_KNOWLEDGE.md` as a knowledge file.
3. Save the Gem and start with a topic.

Gemini CLI is different from Gemini chat: use the generated `GEMINI.md` in a workspace. Check current Gemini product migration and availability notices before rollout.

Official guide: https://support.google.com/gemini/answer/15146780

## Important limitations

- Native instruction files steer an agent; they do not install SelfLearn360's Python runtime, grant filesystem access, add web search, or guarantee tool invocation.
- ChatGPT Projects, Claude Projects and Gemini Gems have product-specific instruction and knowledge mechanisms. Their file persistence, tools and limits differ.
- Cross-provider consistency means common workflows, record schemas, rubrics and acceptance tests—not identical prose or identical model reasoning.
- A prompt/rules file is not a security boundary. Enforce safety in the AIPLF runtime, tool permissions and output checks as well as model instructions.
- Test each exact product surface and version. Support in an IDE extension does not prove support in the vendor's consumer chat application.
