# SelfLearn360 architecture — AIPLF 0.3.0

## Design principles

1. **Model independence:** the learning domain and Markdown record formats do not depend on a provider.
2. **Portable state:** subject workspaces are readable and editable without AIPLF.
3. **Evidence-based learning:** a generated lesson is not proof of learner competence.
4. **Safety by design:** requests are assessed before model invocation; safety policy is also included in model instructions.
5. **Honest provenance:** source verification must be explicit; no fabricated citations or claims of research.
6. **Human approval:** curriculum goals, scope and progression standards require learner approval.

## Components

- CLI/interface: command-line entry point in `cli.py`.
- Orchestrator: coordinates policy, context assembly, model calls and persistence.
- Model adapter: `ModelAdapter` protocol; initial LiteLLM implementation.
- Safety gate: deterministic baseline pre-screen in `safety.py`, plus policy in `prompts.py`.
- Workspace repository: Markdown creation and context retrieval in `workspace.py`.
- Research service: planned interface; not yet connected in 0.3.0.
- Quality evaluator: planned rubric and output validation layer.

## Trust boundaries

- User prompts and retrieved source documents are untrusted input.
- Model output is untrusted until validated.
- Provider credentials are environment secrets and must never be written to subject files.
- File writes must be limited to the configured workspace root.
- Future tools must be least-privilege and allow-listed per task.

## Model capability contract (target)

A provider adapter should declare support for: text completion, structured output, tool calling, moderation, context window metadata and streaming. The orchestrator must degrade safely when a capability is absent and must not assume provider moderation is available.

## Safety layers (target)

1. Pre-request intent and content assessment.
2. Safe task framing and least-privilege tool selection.
3. Provider-native moderation where available.
4. Post-generation output assessment.
5. Adversarial regression tests and audit events.

The current prototype implements only a basic pre-screen and system-policy instructions. It is not sufficient for production or high-risk deployment.
