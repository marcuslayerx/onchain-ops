# Locked canonical examples

These files are the release-facing, snapshot-style examples for the current fixture set.

They are intended to be treated as **canonical artifacts** for docs, demos, screenshot generation, and downstream contract review.

## What is locked here

### Human-readable markdown snapshots
- `safe-multisend-upgrade.review.md`
- `squads-upgrade-bundle.review.md`

These are the current signer-facing markdown examples and should only change when CLI rendering or review semantics intentionally change.

### Stable JSON contract examples
- `safe-review.contract.json`
- `squads-review.contract.json`

These are intentionally compact, field-complete examples of the public `ReviewReport` contract. They exist so integrators can inspect stable keys and nesting without reverse-engineering tests.

## Fixture coverage status

Current fixtures in `tests/fixtures/`:
- `safe_multisend_upgrade.json` — locked with markdown + JSON example
- `squads_upgrade_bundle.json` — locked with markdown + JSON example
- `safe_multisend_ambiguous.json` — semantics documented in `OUTPUT_CONTRACT.md`; add a full blocked-confidence snapshot in CI automation
- `squads_partial_decode.json` — semantics documented in `OUTPUT_CONTRACT.md`; add a full blocked-confidence snapshot in CI automation

## Update rule

If any locked example changes, treat it as a release-surface change:
1. confirm the change is intentional,
2. update `OUTPUT_CONTRACT.md` if a public field/meaning changed,
3. update `RELEASE_NOTES.md`,
4. re-review the onboarding docs for consistency.
