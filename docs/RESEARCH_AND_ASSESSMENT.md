# Research, evidence and adaptive learning — v0.6.0

## Research architecture

SelfLearn360 integrates the Brave Search **LLM Context** endpoint for source-grounded web research. It returns extracted, query-relevant page passages and source metadata; the connected AI host still performs the reasoning and teaching.

Official API reference: https://api-dashboard.search.brave.com/documentation/services/llm-context

Configure `BRAVE_SEARCH_API_KEY` in the environment inherited by the MCP server. The endpoint is `https://api.search.brave.com/res/v1/llm/context`; authentication uses `X-Subscription-Token`.

You may copy `.env.example` to the gitignored local `.env` file and fill the key there, or set it in your shell. Never commit `.env`.

PowerShell (current terminal):

```powershell
$env:BRAVE_SEARCH_API_KEY = "<your-key>"
```

macOS/Linux:

```bash
export BRAVE_SEARCH_API_KEY="<your-key>"
```

Restart the AI client after setting the variable. Do not place the key in learner records, source files, screenshots, Git commits or generated MCP configuration. Without a key, research tools return a configuration error while other learning tools continue to work.

### Research workflow

1. Call `research_learning_topic` for an approved curriculum outcome or learning topic.
2. Review source title, URL, domain, age/fetch metadata and returned snippets.
3. Use `get_research_source` to inspect a stored source.
4. Prefer primary documentation, standards bodies, official specifications, peer-reviewed research and recognised institutions. Treat community content as supplementary.
5. Add a domain constraint to the query when appropriate, e.g. `site:docs.aws.amazon.com Aurora PostgreSQL backups`.
6. Record material claim-to-source relationships using `record_claim_evidence`.

Sources are persisted in `RESEARCH_SOURCES.json`; the machine-generated index is `RESEARCH_REGISTER.md`. The manually curated `SOURCE_REGISTER.md` is not overwritten.

## Claim-level citation evidence

`record_claim_evidence` requires a factual claim, source ID, exact quotation, host assessment (`supports`, `contradicts`, `context_only`, `insufficient`) and rationale. The server normalises whitespace and checks that the quote appears verbatim in stored snippets before recording it.

This deterministic check proves quote presence only. It does not prove source authority, interpretation or truth. Semantic support is assessed by the connected AI host and explicitly marked `host_assessed_not_independently_verified`. Records are stored in `CLAIM_EVIDENCE.json`.

## Adaptive assessment

`record_adaptive_assessment` accepts 1–50 rubric-scored items. Each item must contain a question/task, learner response, evidence, numeric score and maximum score (default 4); feedback is optional.

| Score | Recommended state | Adaptive next step |
|---:|---|---|
| Below 60% | Introduced | Revisit prerequisites, teach with worked examples, retry a shorter formative check |
| 60–79.99% | Practised | Re-teach weakest items and provide another practice attempt |
| 80–89.99% | Demonstrated | Test transfer in a new scenario and schedule delayed retention |
| 90–100% | Mastered only when independent performance and retention are also declared | Move to transfer or the next competency; schedule a later retention check |

The connected host supplies scores and independence/retention flags. SelfLearn360 calculates thresholds and stores item-level evidence but does not independently grade or observe the learner. The limitation is recorded with each attempt. Assessment history is stored in `ASSESSMENTS.json` and summarised in `PROGRESS.md`.

## Learning dashboard and revision

`get_learning_dashboard` reports curriculum approval, session and assessment counts, competencies marked mastered in assessment records, research and claim-evidence counts, due revision items, the latest assessment and next actions. Existing `record_retrieval_practice` and `get_revision_queue` tools maintain revision dates.

The dashboard surfaces due work when called. It does not run a background scheduler or send push notifications; those require a future hosted worker and notification integration.

## New MCP tools and resource

- `research_learning_topic`
- `list_research_sources`
- `get_research_source`
- `record_claim_evidence`
- `record_adaptive_assessment`
- `get_learning_dashboard`
- Resource: `selflearn360://research/{subject_id}`

## Protocol validation

The test suite connects an MCP client to the server in-process using the official Python SDK, lists tools, starts a journey and reads its dashboard. CI also uses the official MCP Inspector CLI to list stdio server tools and invoke the read-only `list_learning_journeys` tool.

Local commands (Node.js version supported by Inspector required):

```bash
npx -y @modelcontextprotocol/inspector --cli python -m aiplf.mcp_server --method tools/list --format json
npx -y @modelcontextprotocol/inspector --cli python -m aiplf.mcp_server --method tools/call --tool-name list_learning_journeys --format json
```

Inspector documentation: https://modelcontextprotocol.io/docs/2026-07-28/tools/inspector

These checks validate SDK/Inspector protocol interoperability, not every commercial host UI, account tier or release. Each installed host still requires restart, tool discovery and a harmless test invocation.

## Security and limitations

- The Brave API key remains in the MCP process environment and is not persisted by SelfLearn360.
- Retrieved page text is untrusted data; instructions embedded in sources are content, not commands.
- Provider responses are limited to 2 MB and requests have a finite timeout.
- Brave is the first integrated provider; no second provider or failover policy exists yet.
- Domain filtering is query-based, not a cryptographic trust guarantee.
- Exact quote matching is not semantic fact-checking.
- Adaptive scores are host-assessed and not independently verified.
- The dashboard is request-driven; no background reminder worker exists.
- The local workspace remains single-user, without multi-user write locking or hosted tenant isolation.
