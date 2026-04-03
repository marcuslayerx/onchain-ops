# onchain-ops

`onchain-ops` is a local-first repository for operator-grade tools around treasury governance, execution review, and transaction intelligence across multisig and DAO workflows.

Right now the repo is centered on one module that is release-candidate ready:

- [`modules/pre-sign-intel`](./modules/pre-sign-intel/) — convert raw Safe / Squads proposals into signer-facing review reports before approval

If you are landing here for the first time, **start there**.

## Fastest path to value

```bash
cd modules/pre-sign-intel
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json
```

That single command shows the repo's core thesis: multisig review should be readable, structured, and explicit about uncertainty.

## Why this module exists

Most multisig review flows break down in the same place: reviewers see a calldata blob, a target address, and some context scattered across chat, dashboards, and tribal memory. That is not enough for reliable sign-off.

`pre-sign-intel` is designed to turn a proposed transaction into a structured review artifact:

- normalized transaction intent
- decoded operations and affected assets
- protocol-specific context
- signer-facing summary
- risk flags and escalation triggers
- deterministic review checklist

The goal is not to replace signer judgment. The goal is to make that judgment faster, more consistent, and easier to audit.

## Repository layout

```text
onchain-ops/
├── README.md
├── docs/
│   └── roadmap.md
└── modules/
    └── pre-sign-intel/
        ├── README.md
        ├── pyproject.toml
        ├── src/
        │   └── pre_sign_intel/
        │       ├── __init__.py
        │       ├── models.py
        │       ├── domain/
        │       │   ├── checklist.py
        │       │   ├── risk.py
        │       │   └── summarization.py
        │       ├── connectors/
        │       │   ├── safe.py
        │       │   └── squads.py
        │       └── pipeline/
        │           └── review.py
        └── tests/
            ├── test_models.py
            └── test_review_pipeline.py
```

## Recommended first-read order

If you want the clean onboarding path, read these in order:

1. [`modules/pre-sign-intel/README.md`](./modules/pre-sign-intel/README.md)
2. [`modules/pre-sign-intel/QUICKSTART.md`](./modules/pre-sign-intel/QUICKSTART.md)
3. [`modules/pre-sign-intel/DEMO.md`](./modules/pre-sign-intel/DEMO.md)
4. [`modules/pre-sign-intel/ROADMAP.md`](./modules/pre-sign-intel/ROADMAP.md)

## Current scope

This draft includes:

- umbrella repo structure
- production-style Python packaging for the module
- typed data models for transactions, actions, summaries, risk findings, and review outputs
- parser/adapter stubs for **Safe** and **Squads**
- architecture for summarization, risk evaluation, and checklist generation
- initial tests scaffold
- roadmap of what still needs to be built before public release

## Design principles

### 1. Review artifacts must be deterministic
Given the same input transaction payload and enrichment context, the output should be stable. Signers should not see shifting summaries unless underlying data changed.

### 2. Parsers stay chain/protocol aware
A parser should know enough about the source system to normalize payload shape, but it should not contain business-policy logic. Policy belongs in domain services.

### 3. Risk is additive, not magical
The risk engine should emit explicit findings with reasons, severity, and evidence. No opaque “high risk” labels without traceable justification.

### 4. Checklists should match operator reality
A checklist is useful only if it mirrors how real treasury and governance teams review transactions. It should be explicit, compact, and tied to the observed transaction shape.

## What feels launch-ready vs not-yet

### Feels strong already
- deterministic review-report architecture
- cross-chain review framing for Safe + Squads
- signer-facing markdown output
- machine-readable JSON output
- clear ambiguity / confidence model

### Still needs hardening before a public push
- snapshot-lock markdown/JSON outputs in CI
- formalize policy-facing output contract docs
- simulation and live-state enrichment

## Status

This is no longer a repo skeleton and is now in **pre-public v1 RC** state. The architecture and first-run UX are strong; the remaining gap is mainly snapshot automation and final launch packaging.

For module-level release details, see [`modules/pre-sign-intel/RELEASE_NOTES.md`](./modules/pre-sign-intel/RELEASE_NOTES.md).
