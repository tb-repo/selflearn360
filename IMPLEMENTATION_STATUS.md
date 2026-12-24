# Implementation status — SelfLearn360 0.3.0

SelfLearn360 is the product identity; AIPLF (AI Personal Learning Framework) is its underlying learning framework.

## Delivered
- Python CLI and provider-neutral LiteLLM adapter.
- Markdown subject workspace creation and session persistence.
- Baseline safety gate and shared learning policy.
- Universal learning steering policy generated from one canonical source.
- Installer for Codex, Claude Code, Gemini CLI, GitHub Copilot, Cursor and Kiro instruction files.
- Chat setup assets and instructions for ChatGPT Projects, Claude Projects and Gemini Gems.
- Installer tests, including preservation of existing files and force-overwrite behaviour.

## Not yet delivered
- Research/search connectors and claim-level source verification.
- Independent moderation/classification and post-generation safety validation.
- Structured curriculum/progress state machine and evidence-validated writes.
- Provider capability negotiation and cross-provider evaluation benchmark.
- Browser UI, user authentication, encrypted secret management and deployment hardening.
- Automatic spaced-revision scheduler.
- Automated installation inside hosted chat products; their Project/Gem settings and knowledge uploads require a one-time user action.

## Verification
- Original v0.3.0 package test suite: 13 tests passed before repository publication.
- Live provider calls have not been validated without configured credentials.
- Platform support must be tested against the exact client, version and account/workspace configuration. Instruction files steer model behaviour; they do not create runtime tools or guarantee safety.

## Maturity
SelfLearn360 0.3.0 is an executable prototype with IDE steering-file generation. It is not a production-ready or high-assurance system. The pattern-based safety gate is only a baseline and must not be the sole control for high-risk use.
