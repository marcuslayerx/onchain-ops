# pre-sign-intel roadmap

## Launch target: Public v1 (near-release)

Current state: **release candidate**. Runtime behavior and tests are stable; remaining work is launch hardening, snapshot coverage, and packaging polish.

This roadmap focuses on the highest-leverage path from local prototype to operator-trusted release.

## Sharpest path to a credible public v1

The fastest way to make this feel complete is **not** adding more chains first. It is closing the loop on the full signer experience:

1. **A new user can run one command in under 2 minutes** and instantly understand the product.
2. **The output reads like a real signer artifact**, not an internal dev dump.
3. **A team can paste in its own proposal JSON** without reverse-engineering fixture structure.
4. **The same proposal produces stable markdown + JSON snapshots** for handoff, demos, and policy consumers.
5. **The tool becomes strict about its own uncertainty** so operators trust the red flags.

That means the next public-v1 work should optimize for:

- first-run clarity
- deterministic output
- real-world fixture credibility
- address/context enrichment
- obvious "stop / escalate" UX

## P0 (must-have before public launch)

1. **Golden fixtures from real payloads**
   - Add anonymized-but-real Safe/Squads payloads with expected normalized actions and risk outputs.
   - Lock markdown snapshots for demo reliability, especially for confidence and ambiguity rendering.
   - Include at least one example each for: routine transfer, upgrade, permission mutation, ambiguous decode, and mixed batch.
   - Status: canonical sample artifacts are now aligned to validated fixture behavior; final step is snapshot automation in CI.

2. **Address and role labeling pass**
   - Add local label resolution map (`known_roles.yaml`) for treasury wallets, upgrade admins, governance executors.
   - Surface labels inline in actions, headlines, and checklist prompts.
   - Make the labels visible enough that a signer immediately recognizes trusted vs unknown surfaces.
   - Status: bundled local registry is active and surfaced in reports; org-specific override docs/examples are the remaining gap.

3. **Strict action fingerprinting**
   - Generate stable per-action fingerprints (`kind+target+signature+value`) for reviewer diffs and approvals.
   - Expose them in JSON first, then optionally in markdown detail blocks.
   - Status: fingerprint strings now render in markdown/JSON; next step is contract documentation + snapshot lock.

4. **Policy-ready risk escalation hooks**
   - Add `required_approvals` hints per finding severity/kind.
   - Prepare output fields for policy engines without coupling to a specific backend.
   - Make escalation language human-readable too, not just machine-readable.

5. **Confidence tuning + explainability**
   - Calibrate ambiguity penalties against real signer reviews.
   - Add snapshot coverage for blocked/low/medium confidence boundaries.
   - Distinguish decode certainty from trust certainty if they need separate scores.
   - Ensure the quick verdict always matches the signer guidance tone.

6. **End-to-end first-use funnel**
   - Keep README, QUICKSTART, DEMO, and example payloads in sync.
   - Add one saved example markdown report in the repo for screenshot-free browsing.
   - Make `--help` and common error paths feel polished enough for non-authors.
   - Status: docs and sample artifacts are now materially closer; the remaining work is automated snapshot coverage.

## P1 (first post-launch hardening)

1. **Token amount normalization**
   - Decimal-aware formatting for ERC20/SPL amounts.
   - Optional fiat context field for operator triage.

2. **Signer UX upgrades**
   - Rich markdown renderer with collapsible detail blocks.
   - Optional condensed JSON profile for bot/policy consumers.
   - Optional `--no-color` / future terminal polish if rich output is added.

3. **Protocol-specific deep decode adapters**
   - Safe module-specific decoding.
   - Squads instruction-account role annotation.

4. **Regression matrix**
   - Edge-case tests: malformed multisend, mixed decode quality, unknown instruction shapes.
   - Add golden JSON/markdown outputs for ambiguous fixtures, not just action counts.

## P2 (ecosystem integration)

1. **Simulation and post-state checks**
   - Plug in simulation provider outputs and compare expected vs simulated effects.

2. **Live state enrichment**
   - Threshold checks, owner set checks, executable state checks.

3. **Connector expansion**
   - Zodiac, custom multisig wrappers, and additional governance execution paths.

## Immediate next sprint recommendation (shortest path to v1)

- Ship CI snapshot tests for the locked artifacts in `examples/locked/`, including blocked-confidence fixtures.
- Finalize public packaging posture (license file + publication metadata pass).
- Add policy-facing fields such as `required_approvals` and `escalation_reason` to risk findings.
- Run clean-environment install + quickstart verification and cut the public v1 tag.

These are now the shortest remaining steps from RC to public v1.
