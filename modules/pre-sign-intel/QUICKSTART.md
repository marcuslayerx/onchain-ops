# pre-sign-intel quickstart

This is the fastest 10-minute onboarding path.

## What you need

- Python 3.11+
- a Safe or Squads proposal payload as JSON

## Quick win (run this first)

From `modules/pre-sign-intel/`:

```bash
# Readable markdown report
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json

# Compact triage version
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json --compact

# Export JSON for bots, pipelines, or archival
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json --format json --output out/safe-review.json
```

## How to read the report

Focus on these sections in order:

1. **Quick verdict** — can this report be used at all, or should review stop?
2. **Review overview** — how many actions, how many risks, how much ambiguity?
3. **Actions** — what the proposal actually does
4. **Risks** — why specific parts need attention
5. **Checklist** — what a signer/operator must verify manually
6. **Ambiguity signals** — what the tool could not fully trust or decode

## Bring your own payload

Replace the fixture path with your own JSON file:

```bash
python -m pre_sign_intel safe my-safe-payload.json
python -m pre_sign_intel squads my-squads-payload.json
```

If you need a starter shape to copy, use:

- `examples/bring-your-own-safe-payload.json`
- `examples/bring-your-own-squads-payload.json`

Minimum expectation for a useful first result:

- include the top-level account/multisig address
- include a target address or program id for each action
- include decoded `method` / `parsed.type` when you have it
- preserve raw value/amount fields as strings

If those fields are missing, the tool still reports what it can, but confidence drops intentionally.

## Known-role labels

The module includes a local registry at `src/pre_sign_intel/data/known_roles.yaml`.

Use it for two things:
- make reports easier to read by turning raw addresses into named roles
- make trust assumptions explicit by attaching a local source and trust note

A label is not an allowlist decision. It only adds local context so reviewers can recognize known surfaces quickly.

## Recommended first demo sequence

Run these in order:

```bash
# 1) Good high-signal Safe bundle
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json

# 2) Safe bundle with decode ambiguity
python -m pre_sign_intel safe tests/fixtures/safe_multisend_ambiguous.json

# 3) Cross-chain Squads bundle
python -m pre_sign_intel squads tests/fixtures/squads_upgrade_bundle.json
```

This shows the core behavior:

- it decomposes actions,
- it flags sensitive changes,
- and it is willing to say **"stop, this is not reviewable enough yet."**

## Common first-use patterns

### Save a markdown handoff artifact

```bash
python -m pre_sign_intel safe my-safe-payload.json --output out/review.md
```

### Save structured JSON for downstream tools

```bash
python -m pre_sign_intel squads my-squads-payload.json --format json --output out/review.json
```

### Show CLI help

```bash
python -m pre_sign_intel --help
```

## What this tool does not do yet

- live API fetching from Safe / Squads
- deep ABI / IDL coverage
- simulation-backed validation
- policy engine decisions
- automatic org-specific address books or allowlists

Those are launch-path items, not hidden features.

## Canonical saved artifacts

If you want to inspect expected output shape before running commands, open:

- `examples/locked/safe-multisend-upgrade.review.md`
- `examples/locked/squads-upgrade-bundle.review.md`
- `examples/locked/safe-review.contract.json`
- `examples/locked/squads-review.contract.json`

For field-by-field stability and escalation semantics, see `OUTPUT_CONTRACT.md`.
