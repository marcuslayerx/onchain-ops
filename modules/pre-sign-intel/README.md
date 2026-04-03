# pre-sign-intel

`pre-sign-intel` turns raw Safe and Squads proposals into signer-ready review artifacts.

If you are staring at calldata, proposal JSON, or an upgrade bundle and asking **"is this actually safe to sign?"**, this module is the first-pass control plane.

## 60-second quickstart

```bash
cd modules/pre-sign-intel

# 1) Review a Safe fixture in readable markdown
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json

# 2) Review the same payload in compact mode for chat / triage
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json --compact

# 3) Export machine-readable JSON for automation or archival
python -m pre_sign_intel squads tests/fixtures/squads_upgrade_bundle.json --format json --output out/review.json
```

If you want a guided first run, start with [`QUICKSTART.md`](./QUICKSTART.md). For a 5-minute walkthrough, use [`DEMO.md`](./DEMO.md).

---

## What you get

For each proposal, the tool aims to answer five practical signer questions:

1. **What is this proposal trying to do?**
2. **Which actions are sensitive?**
3. **What is still ambiguous or missing?**
4. **What should I manually verify before signing?**
5. **Is this report good enough to rely on, or should review stop here?**

Every report includes:

- a plain-English summary
- decomposed actions with role/address trust cues
- packaged local known-role / known-address labels for signer-friendly target naming
- explicit risk findings with rationale/remediation
- a signer checklist
- ambiguity codes when decode/trust is incomplete
- a confidence score plus signer guidance
- stable per-action fingerprints for reviewer diffs and saved artifacts

---

## Who this is for

`pre-sign-intel` is built for:

- multisig signers
- treasury / protocol operators
- governance reviewers
- incident responders who need a fast first-pass read
- internal tooling teams who want deterministic JSON handoff

It is especially useful when batched execution, upgrade flows, or authority changes make the raw proposal hard to review safely.

---

## Trust model

`pre-sign-intel` is a **review aid**, not an approval oracle.

- It does **not** prove a payload is safe.
- It does **not** replace simulation, change-management review, or human sign-off.
- It does **not** infer trust for upgrades, delegated approvals, or partially decoded payloads.
- A **low** or **blocked** confidence report should be treated as **not enough for signer-only approval**.

The core philosophy is simple: **make the transaction legible, make uncertainty obvious, and make the remaining human checks impossible to ignore.**

### Local known-role registry

`pre-sign-intel` now ships with a small local registry at `src/pre_sign_intel/data/known_roles.yaml`.

Use it to annotate:
- well-known system surfaces (for example Safe MultiSend or canonical Solana programs)
- org-specific trusted names for proxy admins, token contracts, vaults, or ops wallets
- fixture/example addresses so shared demos stay readable and deterministic

Important trust cue: a local label is **context**, not proof. The renderer shows both the human label and the registry source so reviewers can tell whether a name came from a built-in system mapping, a fixture example, or a future org-maintained registry.

---

## Current RC capabilities

### Connectors
- **Safe (EVM)**
  - single-call parsing
  - multisend expansion into sub-actions
  - transfer / governance / upgrade / Safe-admin heuristics
  - allowance-mutation detection (`approve`/allowance variants) with explicit ambiguity signaling
- **Squads (Solana)**
  - instruction bundle decomposition
  - SOL + SPL transfer/approve heuristics
  - upgradeable-loader and authority mutation detection
  - partial-decode ambiguity warnings

### Domain analysis
- signer-facing summary generation
- deterministic risk findings with rationale + remediation
- checklist generation linked to risk codes
- structured ambiguity signals with explicit codes
- report-level confidence score + confidence level

### CLI report rendering
- readable markdown report for demos and signer handoff
- structured JSON output for downstream systems
- compact mode for quick operator triage
- `--output` support for saving reports to files
- signer guidance that explains when review should pause
- inline trust cues, related addresses, reviewer-focus hints, and local label provenance on each action

---

## First-run commands people actually need

```bash
# Review a Safe proposal in markdown
python -m pre_sign_intel safe path/to/payload.json

# Review a Squads proposal in markdown
python -m pre_sign_intel squads path/to/payload.json

# Save JSON output to a file
python -m pre_sign_intel safe path/to/payload.json --format json --output out/review.json

# Fast triage view for chat or incident notes
python -m pre_sign_intel safe path/to/payload.json --compact

# Show built-in CLI help
python -m pre_sign_intel --help
```

---

## Canonical example output (excerpt)

The sample artifacts in `examples/` are generated from the validated fixture set and are intended to match current CLI behavior.

```markdown
# Safe proposal for 0xA11CE...SAFE: sensitive action(s) require elevated review

> Quick verdict: **review carefully before signing**

## Review overview
- Source: `safe`
- Source id: `0xsafe-multisend-upgrade`
- Account: `0xA11CE...SAFE`
- Network: `1`
- Actions parsed: **3**
- Risk findings: **4** (1 high, 3 medium)
- Ambiguity signals: **2**
- Confidence: **medium** (67/100)

## Signer trust guidance
- Confidence rationale: Confidence is medium (67/100): signer review still depends on resolving 2 ambiguity signal(s): BATCH_REVIEW_REQUIRED, UPGRADE_TRUST_UNVERIFIED.
- Signing guidance: Use this report as a starting point only; manually verify sensitive targets, decoded intent, and execution ordering before signing.

## Actions
- **A01 · upgrade** — Batched Safe subcall invoking upgradeTo on 0xProxyAdmin...
- **A02 · transfer** — Batched Safe subcall invoking transfer on 0xToken...
- **A03 · governance** — Batched Safe subcall invoking castVote on 0xGovernor...

## Ambiguity signals
- `BATCH_REVIEW_REQUIRED` — Safe transaction expands into multiple sub-actions; review the full bundle and ordering, not just one decoded call.
- `UPGRADE_TRUST_UNVERIFIED` — Upgrade-like action detected without a trusted implementation annotation; signer must verify implementation provenance manually.
```

---

## Fixtures and canonical artifacts

The fastest way to understand the product is to run the included fixtures:

- `tests/fixtures/safe_multisend_upgrade.json` — strong happy-path Safe demo
- `tests/fixtures/safe_multisend_ambiguous.json` — blocked-confidence Safe demo
- `tests/fixtures/squads_upgrade_bundle.json` — high-signal Squads bundle
- `tests/fixtures/squads_partial_decode.json` — partial-decode / ambiguity demo

There is also a copy-paste starter file at [`examples/bring-your-own-safe-payload.json`](./examples/bring-your-own-safe-payload.json) for teams creating their own review samples.

Repo-browsable canonical artifacts:

- [`examples/locked/safe-multisend-upgrade.review.md`](./examples/locked/safe-multisend-upgrade.review.md)
- [`examples/locked/squads-upgrade-bundle.review.md`](./examples/locked/squads-upgrade-bundle.review.md)
- [`examples/locked/safe-review.contract.json`](./examples/locked/safe-review.contract.json)
- [`examples/locked/squads-review.contract.json`](./examples/locked/squads-review.contract.json)
- [`examples/locked/README.md`](./examples/locked/README.md)

---

## Project layout

- `src/pre_sign_intel/connectors/`
  - `safe.py`
  - `squads.py`
- `src/pre_sign_intel/domain/`
  - `checklist.py`
  - `confidence.py`
  - `risk.py`
  - `summarization.py`
- `src/pre_sign_intel/pipeline/review.py`
- `src/pre_sign_intel/cli.py`
- `tests/fixtures/`
- `tests/`

---

## Onboarding path

If you are preparing this module for teammates or external users, use this order:

1. read [`QUICKSTART.md`](./QUICKSTART.md)
2. run the Safe fixture
3. run the ambiguous fixture
4. export JSON with `--output`
5. review [`ROADMAP.md`](./ROADMAP.md) for the remaining launch path

This sequence teaches the core behavior early: not just “decode,” but also **“stop when uncertainty is too high.”**

### What the new trust cues mean

Each action now tries to surface four signer-friendly anchors:

- **target display** — what surface you are really touching, not just a raw address
- **trust cues** — why the address/program deserves extra scrutiny
- **reviewer focus** — the shortest human instruction for what to verify next
- **fingerprint** — a stable action identifier you can diff across reviews or approvals
- **local label provenance** — whether a human-readable name came from the bundled registry and which source tagged it

---

## Release posture (RC)

This module is intentionally local-first and deterministic. It does **not** yet include:
- source API clients,
- deep protocol ABI/IDL decoding,
- simulation backends,
- policy engine integration,
- live address intelligence.

The report contract (`ReviewReport`) is stable and suitable for downstream integrations.

See [`OUTPUT_CONTRACT.md`](./OUTPUT_CONTRACT.md) for stable field semantics (including confidence, trust cues, fingerprints, and escalation behavior).

---

## Development

```bash
cd modules/pre-sign-intel
python -m pytest
```

---

## Release notes + next steps

- See [`RELEASE_NOTES.md`](./RELEASE_NOTES.md) for the RC summary.
- See [`PUBLIC_RELEASE_CHECKLIST.md`](./PUBLIC_RELEASE_CHECKLIST.md) for release packaging readiness.
- See [`ROADMAP.md`](./ROADMAP.md) for the shortest path to public v1.
