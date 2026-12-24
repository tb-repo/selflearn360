# Universal AI Integration Architecture — v0.7.0

## Status and intent

This document defines the v0.7.0 architecture direction. It is a design and implementation contract, not a claim that every adapter is already implemented or validated.

SelfLearn360 is an AI-independent learning orchestration platform. It does not provide or require its own chatbot, foundation model, model subscription or mandatory API key. Customers bring the AI assistants and capabilities they already use.

## Product principles

1. **Bring Your Own AI (BYOAI):** the customer chooses the assistant, model, subscription and provider.
2. **No mandatory model API key:** core learning orchestration and supported host integrations work without a SelfLearn360-managed model key.
3. **Protocol pluralism:** MCP is the preferred tool integration where available, but not the only integration mechanism.
4. **Stable learning contracts:** all adapters map to the same provider-neutral journey, curriculum, session, assessment, evidence and progress contracts.
5. **Capability honesty:** integrations declare what they can and cannot do. Never imply persistence, research or tool invocation when the host cannot provide it.
6. **Learner-owned state:** SelfLearn360 is the source of truth for durable learning state; host chat history is not the canonical learner record.
7. **Progressive enhancement:** a basic instruction-only integration remains useful; richer capabilities are enabled when the host supports tools, connectors, file exchange or APIs.
8. **Least privilege and portability:** adapters request only the permissions needed and keep learner data exportable.

## Logical architecture

```text
Customer / Learner
   |
   +-- IDE assistant (MCP, native tools, project rules)
   +-- Hosted chatbot (MCP connector, custom GPT/project, app connector)
   +-- Regular chatbot (instructions + context import/export)
   +-- Customer-managed API integration (optional)
             |
             v
     Integration adapters
       - MCP adapter
       - Instruction/context adapter
       - File exchange adapter
       - Optional provider/API adapter
             |
             v
     Canonical SelfLearn360 contracts
       - Journey and learner profile
       - Curriculum and approval
       - Session and learning evidence
       - Competency and assessment
       - Research source and claim evidence
       - Revision and progress dashboard
             |
             v
     Orchestration services + persistence
```

The integration layer translates transport-specific requests into canonical application service calls. Business rules must not be duplicated inside individual adapters.

## Integration modes and capability tiers

| Tier | Mechanism | Expected capabilities | State behaviour |
|---|---|---|---|
| A | Native MCP host | Tool/resource discovery, workflow operations, structured state reads/writes | Direct persistence through MCP |
| B | Native host connector or tool API | Equivalent operations through a supported connector/API | Direct persistence where connector supports writes |
| C | Project/custom instructions | Teaching, curriculum drafting, learner-led assessment | Explicit context export/import; no assumed automatic sync |
| D | File-based exchange | Import/export portable learner context and evidence | User-mediated synchronisation |
| E | Customer-managed model API | Optional direct model invocation plus canonical service calls | Direct persistence subject to configured adapter |

The tier is not a quality ranking. It describes available integration capabilities. A host may support multiple tiers.

## Capability negotiation

Each adapter should publish a capability manifest. Minimum fields:

- adapter identifier and version
- transport/protocol
- supported operations
- read/write support
- structured output support
- resource/context support
- research capability and provenance support
- authentication mode
- state synchronisation mode
- known limitations

Capabilities should be explicit booleans or enumerated values, not inferred from a product name. Host products and feature availability change by version, account and deployment.

Suggested operation identifiers:

- `journey.read`, `journey.start`
- `curriculum.draft`, `curriculum.approve`
- `session.record`
- `assessment.record`, `competency.record`
- `research.retrieve`, `evidence.record`
- `revision.read`, `revision.record`
- `dashboard.read`
- `context.export`, `context.import`

An adapter must not advertise an operation it cannot execute. Read-only integrations must not be presented as synchronised.

## Canonical interaction contract

All adapters must preserve the following rules:

1. Read existing learner state before starting or continuing a journey.
2. Never overwrite an approved curriculum without an explicit learner-approved transition.
3. Record sessions separately from competency attainment.
4. Competency status requires learner-produced evidence.
5. Mastery requires the existing independent-performance and retention conditions.
6. Assessment scores must identify their source (host-supplied, rubric-calculated or independently verified).
7. Research retrieval is not fact verification; source provenance must survive adapter translation.
8. Imported context is untrusted input and must be validated before it changes canonical state.
9. Every write should be attributable to an actor/adapter and carry an idempotency key where supported.
10. When automatic write-back is unavailable, provide an explicit export/import path and explain the limitation.

## Context synchronisation

Three modes are supported by design:

- **Live:** host invokes SelfLearn360 tools and state is persisted immediately.
- **Round-trip:** host exports a portable context package; the user later imports the updated package.
- **Session-only:** host receives a limited context snapshot for a conversation, but no persistent update is claimed.

Portable context packages must include schema version, journey identifier, export timestamp, data provenance and a clear distinction between confirmed records and host-generated suggestions. Import must validate schema version, journey ownership, allowed fields and duplicate/idempotency identifiers.

Do not use free-form chat transcripts as the canonical state format.

## Security and privacy requirements

- Do not put provider API keys in learner context, prompt files, repository configuration or exported packages.
- Keep provider credentials in the customer's own secret store/environment.
- Do not send learner data to an optional provider unless the customer explicitly configures that provider.
- Treat instructions and retrieved content from external sources as untrusted data.
- Apply authorisation at the service boundary, not only in prompt instructions.
- Future hosted deployments require authentication, tenant isolation, TLS, audit trails, rate limits, retention controls and backup/restore.
- File-based context packages should support redaction and avoid exporting unnecessary personal information.

## Research capability

Research is an optional capability, not a required API dependency. Adapters may use:
- research built into the customer's AI assistant;
- a customer-configured search connector;
- an optional SelfLearn360 research provider such as Brave;
- a future organisation-managed research gateway.

Regardless of provider, preserve source title, canonical URL, publisher/domain, retrieval timestamp, relevant excerpt and verification status. Never equate retrieval with source authority or claim verification.

## Error and fallback behaviour

- If MCP is unavailable, use another configured adapter or explain that only instruction/context mode is available.
- If a host cannot persist state, offer exportable context and label it unsynchronised.
- If a tool call fails, do not claim that the state was saved.
- If the host lacks structured output, use a documented human-readable exchange format and require validation on import.
- If no research capability is available, continue teaching from existing trusted material or ask the learner to provide sources; do not fabricate citations.

## Delivery sequence

1. Define and version canonical interaction schemas.
2. Implement capability manifest and adapter registry.
3. Keep MCP as the first fully stateful adapter and map it to the canonical contracts.
4. Add portable context export/import for non-MCP chatbots.
5. Publish host-specific instruction packages generated from common source templates.
6. Add conformance tests that run the same contract scenarios against each adapter.
7. Add customer-managed provider adapters only where there is demonstrated demand.
8. Add hosted connector/OAuth support as a separate security-reviewed deployment milestone.

## Acceptance criteria

- A user can use the learning framework without supplying a model API key.
- A supported MCP assistant can read and write canonical learner state.
- A regular chatbot can use a portable instruction/context package without falsely claiming automatic persistence.
- At least two different integration mechanisms pass the same canonical contract tests.
- Optional research providers can be enabled or disabled without breaking core learning workflows.
- Provider-specific code does not contain duplicated learning business rules.
- Capability limitations and state-sync mode are visible to the user.


## v0.7.0 implementation status

The first executable universal-integration slice is now implemented in the local MCP adapter:

- `get_integration_capabilities` returns a versioned capability manifest, including transport and state synchronisation mode.
- `export_learner_context` exports a versioned JSON snapshot containing learner profile, curriculum, progress, sessions, assessments, research provenance and revision records.
- `import_learner_context` validates schema version, journey identity, timestamp, sync mode and update shape, then queues the package for review.
- `list_context_imports` exposes pending imports.

Import is deliberately **review-gated**: it does not silently merge untrusted host output into canonical learner state. Approved updates must be applied through the appropriate learning workflow tools. Duplicate package hashes are detected.

The portable instruction template is the fallback for chat-only hosts. It must be supplied with a current exported context package to continue from durable state; without one, it must not claim to know the learner's saved progress.

This release slice does not yet implement native adapters for every commercial AI host, an adapter plug-in loader, automatic file watching, or authenticated hosted connectors. The capability manifest is currently returned by the MCP adapter; other adapters can implement the same contract in later milestones.


### File-based bridge implementation

For chat-only assistants that cannot call MCP tools, the repository now provides optional CLI commands:

- `selflearn360 context-export` writes a versioned learner context JSON file.
- The learner supplies that package and the portable assistant instruction template to the chosen chatbot.
- `selflearn360 context-import` validates the returned package and queues its proposed updates.
- `selflearn360 context-imports` lists pending packages.
- `selflearn360 context-apply --approve` applies supported updates only after explicit learner approval.

This gives non-MCP hosts a usable integration path without a SelfLearn360 model API key. It is a manual file round trip, not a live connection. Supported imported update types are session records, retrieval-practice outcomes and rubric-based assessment records; curriculum replacement and direct competency overrides are excluded.
