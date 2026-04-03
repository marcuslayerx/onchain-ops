# Roadmap: pre-sign-intel

## What this draft establishes

- repo-native umbrella structure for `onchain-ops`
- a focused, well-scoped first module: `pre-sign-intel`
- typed internal review model
- connector boundaries for Safe and Squads
- domain boundaries for summary, risk, and checklist generation
- initial unit test harness
- local CLI surface for file-based review generation
- realistic Safe and Squads fixtures for regression work

## What now exists locally

### Implemented in this hardening pass

- Safe parser now expands a `multiSend` batch into per-subcall actions
- Safe heuristics now classify upgrade, governance, permission, and transfer intents
- Squads parser now decomposes instruction bundles into normalized actions
- risk logic now flags batch complexity, governance actions, incomplete transfer detail, and sensitive admin surfaces
- checklist logic now escalates for high-severity findings and adds bundle/authority-specific reviewer tasks
- docs now show local demo usage and fixture-driven canonical examples

## What must exist before public release (RC gap)

### 1. Source integrations

- implement authenticated Safe transaction retrieval
- implement Squads transaction retrieval and normalization from live source APIs
- support version differences across source payloads
- capture source metadata needed for auditability

### 2. Decoding and enrichment

- decode calldata into human-meaningful actions without relying only on source-provided decoded blobs
- enrich addresses with labels, protocol names, and contract roles
- resolve token metadata, decimals, and asset movements
- support broader batched / nested Safe patterns
- support deeper Solana instruction decomposition and account-role annotation

### 3. Simulation and validation

- dry-run execution where possible
- state-delta previews for token and governance actions
- invariant checks for treasury safety rules
- signer-threshold and proposer verification

### 4. Policy engine

- allowlists and deny heuristics
- environment-specific risk profiles
- escalation rules by treasury size, protocol, or action type
- reviewer acknowledgment requirements by severity class

### 5. Human-facing surfaces

- richer CLI output modes and saved review pack generation
- machine-readable JSON output contract snapshots / golden files
- markdown review packs for async approval workflows
- optional API service / dashboard integration

### 6. Testing and quality

- golden-file tests for summaries and findings (highest-priority remaining item)
- regression tests for known failure modes and malformed payloads
- mypy, Ruff, coverage thresholds, and CI
- curated production-anonymized fixture corpus

## Suggested build order (from RC to v1)

1. snapshot-lock current Safe and Squads markdown/JSON outputs
2. document the normalized model and CLI JSON contract as stable v1 interfaces
3. add policy configuration and signer-threshold validation fields
4. deepen decoding/enrichment adapters
5. add simulation-backed findings
6. add review pack rendering and downstream integrations

## Open questions

- What is the canonical review unit: transaction, proposal, batch, or execution intent?
- Should summaries remain fully rules-based, or allow model-assisted phrasing inside a deterministic envelope?
- How should Safe and Squads parity be handled when payload semantics diverge?
- Which risk findings should block approval vs. merely escalate review?
- How should chain-specific simulation confidence be exposed to signers without creating false certainty?
