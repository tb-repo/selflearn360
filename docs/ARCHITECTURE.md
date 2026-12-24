# SelfLearn360 architecture — v0.4.0

## Architecture principle

SelfLearn360 is a **bounded coordinator with deterministic workflow controls**, not a multi-agent swarm. The model is replaceable. SelfLearn360 owns the learner state and the transitions that must not be left to model memory.

## Runtime architecture

```text
Learner
  |
  v
MCP host (ChatGPT / Claude / Gemini / IDE agent)
  | model conversation + MCP calls
  v
SelfLearn360 MCP server
  |-- deterministic orchestration service
  |-- baseline safety gate
  |-- curriculum approval state
  |-- learner evidence and competency ledger
  |-- spaced revision scheduler
  |-- portable local repository (Markdown / JSON)
```

The MCP server does not call an LLM. The host model handles discovery dialogue, explanations, practice and feedback. The server exposes narrowly scoped tools to create/read state and record validated workflow transitions. This keeps model-provider credentials outside the SelfLearn360 state service.

## Components

- **MCP interface:** `mcp_server.py` exposes tools and resources using the official MCP Python SDK.
- **Orchestration service:** `orchestration.py` enforces lifecycle transitions, input bounds, approval and evidence rules.
- **Workspace repository:** `workspace.py` creates portable Markdown subject workspaces and append-only session transcripts.
- **Revision scheduler:** JSON schedule stored in each subject workspace; deterministic interval calculation.
- **Safety gate:** baseline deterministic pre-screen in `safety.py`, plus the AIPLF policy resource.
- **Legacy CLI/model adapter:** retained for standalone interactive use; not required for MCP operation.

## State model

Each subject workspace contains:
- `LEARNER_PROFILE.md` — learner-supplied goal, level and time budget.
- `CURRICULUM.md` — current curriculum; active only after explicit approval.
- `CURRICULUM_DRAFT.md` — proposed changes awaiting approval.
- `PROGRESS.md` — session and competency evidence.
- `SOURCE_REGISTER.md` — source provenance register.
- `sessions/` — timestamped transcripts.
- `REVISION_QUEUE.json` — spaced-revision schedule.
- `learning-materials/` — reusable materials.

Markdown is the human-readable source of truth for the learning contract and progress. JSON is used for the scheduler's structured dates and intervals.

## Tool boundaries

- Starting a blocked topic does not create a workspace.
- Existing journeys are resumed rather than duplicated.
- A curriculum draft is never active until explicit learner approval.
- Replacing an existing active curriculum requires a separate explicit confirmation.
- Recording a session does not award competency.
- Competency is recorded only against an approved curriculum and evidence.
- Mastered requires both independent performance and a passed retention check.
- Retrieval scheduling uses deterministic intervals; it does not infer mastery.
- Subject identifiers are slug-normalised and writes are constrained to the configured workspace.

## Transports and trust boundaries

- **stdio:** default for local MCP clients; the host launches the server as a subprocess.
- **Streamable HTTP:** enabled for loopback development only.
- **Remote binding:** intentionally rejected until authentication and deployment controls exist.
- User prompts, retrieved content and model output remain untrusted.
- Provider credentials are not stored in subject workspaces.
- The current implementation is single-user/local and does not support shared concurrent writes.

## Future safety and quality layers

1. Pre-request policy assessment and bounded task framing.
2. Least-privilege tool permissions and validated state transitions.
3. Provider-native moderation where available.
4. Independent post-generation output assessment.
5. Authoritative research retrieval with claim-level source provenance.
6. Adversarial regression tests and auditable events.
7. Cross-provider evaluation against a common learning-quality rubric.

The current prototype implements only baseline deterministic checks and explicit state controls. It is not a high-assurance security boundary or production multi-user service.
