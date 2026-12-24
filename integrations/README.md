# Integration assets

This directory contains portable integration assets and versioned contracts for connecting customer-owned AI assistants to SelfLearn360.

## Design rules

- No model API key is required for the core learning framework.
- MCP is the preferred stateful integration when the host supports it, but adapters are not limited to MCP.
- Project instructions and context packages are for hosts without tool/connector support; they do not provide automatic state synchronisation.
- All adapters must map to the canonical contracts in `schemas/`.
- Do not put credentials or secrets in these files.

See [Universal AI Integration Architecture](../docs/UNIVERSAL_AI_INTEGRATION.md).
