# SelfLearn360

**Universal AI-Powered Learning Ecosystem**  
*Own Your Learning. Grow Without Limits.*

SelfLearn360 is an AI-agnostic learning ecosystem built around the **AIPLF (AI Personal Learning Framework)**. It is intended to make structured, personalised learning portable across AI assistants, IDE agents and model providers.

> **Current release: 0.3.0 prototype.** The current repository contains the executable Python foundation and universal IDE/chat steering assets. It is not yet a production-ready, multi-user hosted platform.

## What is available in v0.3.0

- Python CLI for starting topics, continuing sessions, drafting/approving curricula, checkpoints and progress inspection.
- LiteLLM-based provider adapter, keeping subject records independent of a specific model provider.
- Portable Markdown subject workspaces for curriculum, progress, source register, session history and learning materials.
- Canonical AIPLF learning and safety policy.
- Steering-file installer for Codex, Claude Code, Gemini CLI, GitHub Copilot, Cursor and AWS Kiro.
- Setup assets for ChatGPT Projects, Claude Projects and Gemini Gems. Hosted chat products require one-time manual setup.
- Automated tests for CLI imports, safety patterns, workspace behaviour and steering generation.

## Design principles

1. **AI agnostic:** separate learning rules and portable learner records from model providers.
2. **360-degree learning lifecycle:** Discover → Diagnose → Design → Approve → Teach → Practise → Evaluate → Adapt → Reinforce → Report.
3. **Evidence-based competency:** lesson delivery is not evidence of mastery; learners must demonstrate capability.
4. **Trusted knowledge:** prioritise authoritative sources, preserve provenance and disclose uncertainty.
5. **Safety by design:** refuse operational assistance that enables cybercrime, unauthorised intrusion, terrorism, weapons development, exploitation of classified information or attacks on critical infrastructure. Safe educational, historical, legal, scientific-foundation, defensive and preventive learning remains in scope.
6. **Human approval:** learners approve curriculum scope and meaningful progression changes.
7. **Portable state:** Markdown records remain readable and editable without SelfLearn360.

## Quick start

### Requirements

- Python 3.10 or newer
- A supported model provider/account, or a local model endpoint supported by LiteLLM

### Install

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -e ".[test]"
```

Copy `.env.example` to `.env` and configure a LiteLLM model identifier and the appropriate provider credentials. Example identifiers are placeholders; use a model available to your account.

```dotenv
AIPLF_MODEL=openai/<model-name>
AIPLF_WORKSPACE=./subjects
```

Never commit `.env`, API keys or other credentials.

### Start a learning journey

```bash
aiplf start "AWS Solution Architecture"
```

Continue the topic, draft and approve its curriculum, add a checkpoint and inspect progress:

```bash
aiplf chat aws-solution-architecture "I want to design secure, resilient and cost-effective AWS solutions."
aiplf design aws-solution-architecture
aiplf approve aws-solution-architecture
aiplf checkpoint aws-solution-architecture "Practised multi-AZ and multi-region trade-offs."
aiplf status aws-solution-architecture
aiplf list-subjects
```

The CLI command remains `aiplf` because AIPLF is the underlying framework.

## IDE and chat integrations

Generate native steering files in a project repository:

```bash
aiplf install-steering --target . --platform all
# or target one platform
aiplf install-steering --target . --platform cursor
```

The installer preserves existing files unless `--force` is explicitly supplied. Review generated files before committing them. For hosted chat products, follow the one-time manual setup guide in [`docs/PLATFORM_INTEGRATIONS.md`](docs/PLATFORM_INTEGRATIONS.md). Project/Gem instructions do not automatically grant local filesystem access or guarantee persistent writes.

## Architecture and project status

- [Architecture](docs/ARCHITECTURE.md)
- [Platform integration guide](docs/PLATFORM_INTEGRATIONS.md)
- [Quality and safety](docs/QUALITY_AND_SAFETY.md)
- [Implementation status](IMPLEMENTATION_STATUS.md)
- [Changelog](CHANGELOG.md)

## Validation

```bash
pytest -q
```

The v0.3.0 source archive passed 13 automated tests before publication. Run the suite in your environment to confirm the checkout and dependencies. Live model-provider calls were not part of that test run.

## Known limitations

- No connected research/search connectors or automated claim-level source verification.
- The current safety gate is a baseline pattern/keyword layer, not a comprehensive classifier or security boundary.
- No independent post-generation moderation, full structured progress state machine or provider capability benchmark.
- No hosted UI, authentication, multi-user isolation, encrypted secret store, audit system or deployment hardening.
- No automatic setup inside hosted chat products.
- Model output and moderation capabilities vary by provider; identical outcomes are not guaranteed.

Do not deploy this prototype as the sole control for high-risk use. See [Quality and safety](docs/QUALITY_AND_SAFETY.md).

## License

MIT. See [`LICENSE`](LICENSE).
