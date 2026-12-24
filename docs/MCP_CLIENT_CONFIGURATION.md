# SelfLearn360 MCP client configuration — v0.5.0

## Purpose

The v0.5.0 installer merges a local SelfLearn360 stdio MCP server entry into project-scoped configuration files for supported developer clients. It does not install Python, install the SelfLearn360 package, launch the client, or prove that a client has connected.

## Install

Install SelfLearn360 into the Python environment you want the client to use:

```bash
python -m venv .venv
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -e ".[test]"
```

From the project root:

```bash
selflearn360 install-mcp --target . --client all
```

Select individual clients with repeated `--client` options:

```bash
selflearn360 install-mcp --target . --client cursor --client gemini
```

The installer uses the current Python executable by default. Override it with `--python` if the target client must launch another environment. The default learner data directory is `<target>/.selflearn360/subjects`; it is added to `.gitignore`. Override it with `--workspace`.

The installer is project-scoped and does not edit user-global configuration. Existing unrelated settings and server entries are retained. If a SelfLearn360 entry already exists with different values, the installer stops rather than silently replacing it. Use `--force` only after reviewing the current entry; it replaces only the SelfLearn360 entry.

## Supported client formats

| Client | Project configuration | Format |
|---|---|---|
| Claude Code | `.mcp.json` | JSON, top-level `mcpServers` |
| Cursor | `.cursor/mcp.json` | JSON, top-level `mcpServers` |
| Gemini CLI | `.gemini/settings.json` | JSON, top-level `mcpServers` |
| GitHub Copilot (native Copilot harness) | `.mcp.json` | Portable JSON, top-level `mcpServers` |
| Kiro | `.kiro/settings/mcp.json` | JSON, top-level `mcpServers` |
| OpenAI Codex CLI / ChatGPT desktop app | `.codex/config.toml` | TOML, `[mcp_servers.selflearn360]` |

Claude Code and the native Copilot harness share the workspace-root `.mcp.json` file. The installer creates one compatible `selflearn360` entry there when either or both are selected.

The generated server command invokes the Python executable selected during installation with `-m aiplf.mcp_server`. The MCP process receives `AIPLF_WORKSPACE` pointing to the learner data directory.

## Verify the connection

1. Restart or reload the target client after installation.
2. Open the client's MCP server management view or command.
3. Confirm that `selflearn360` is connected.
4. Confirm that tools such as `start_learning_journey`, `get_learning_state` and `save_curriculum_draft` are listed.
5. Make a low-risk test call, for example listing journeys or starting a harmless learning topic.
6. Confirm that a journey is persisted under the configured workspace.

Configuration-file creation is not proof of protocol compatibility. The actual client connection and tool invocation must be verified in the installed client version.

## Product-specific boundaries

- **ChatGPT desktop app and Codex:** share the Codex MCP configuration. The project-scoped `.codex/config.toml` created here applies only to a trusted project; Codex also supports user configuration at `~/.codex/config.toml`.
- **ChatGPT web:** does not load local stdio configuration files. Its MCP workflow uses a hosted/plugin connection. The local installer does not publish or host SelfLearn360 and does not configure ChatGPT web.
- **ChatGPT Projects, Claude Projects and Gemini Gems:** these chat-only project spaces are not the same as their respective coding/CLI clients. Use the manual setup instructions in `docs/PLATFORM_INTEGRATIONS.md`; do not assume they can launch a local stdio process.
- **GitHub Copilot:** this guide targets the native Copilot harness and portable `.mcp.json` format. It does not generate the deprecated VS Code Local harness `.vscode/mcp.json` format.
- **Remote/cloud workspaces:** a local stdio command runs in the environment that hosts the client. Python and the SelfLearn360 package must be installed in that same environment, and the workspace path must be valid there.

## Security and data handling

- Review every generated configuration before trusting or enabling the server. A stdio MCP server runs a local process with the permissions of the client process.
- Learner records are written to the configured local directory. Keep it private and back it up.
- The generated project config contains a machine-specific Python executable and absolute workspace path. Review these before committing the configuration to a shared repository.
- Do not add secrets to MCP config files or learner records.
- The v0.5.0 MCP server remains a single-user local prototype. Do not expose its development HTTP transport publicly.

## Official configuration references

- Claude Code MCP: https://code.claude.com/docs/en/mcp
- Cursor MCP: https://docs.cursor.com/context/mcp
- Gemini CLI MCP: https://github.com/google-gemini/gemini-cli/blob/main/docs/tools/mcp-server.md
- GitHub Copilot MCP configuration: https://code.visualstudio.com/docs/agents/reference/mcp-configuration
- Kiro MCP configuration: https://kiro.dev/docs/mcp/configuration/
- OpenAI Codex / ChatGPT MCP: https://learn.chatgpt.com/docs/extend/mcp
