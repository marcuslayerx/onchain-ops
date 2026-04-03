# pre-sign-intel release notes

## v1.0.0 (2026-04-02)

This marks the official v1.0.0 public release of `pre-sign-intel`. The project has moved from a local draft to a stable, operator-grade transaction review tool.

### Highlights

- Snapshot tests added to lock expected output against canonical examples.
- Added MIT License for public open-source distribution.
- Package metadata updated for `1.0.0` stable release.
- Locked canonical artifacts are established for release-facing docs and demos:
  - `examples/locked/safe-multisend-upgrade.review.md`
  - `examples/locked/squads-upgrade-bundle.review.md`
  - `examples/locked/safe-review.contract.json`
  - `examples/locked/squads-review.contract.json`
  - `examples/locked/README.md`
- Stable output contract documentation added:
  - `OUTPUT_CONTRACT.md` (confidence semantics, trust cues, fingerprints, escalation behavior)
- Packaging/release-readiness checklist added:
  - `PUBLIC_RELEASE_CHECKLIST.md`

### What is stable in v1.0.0

- Safe + Squads local file review flows
- Markdown + JSON report rendering
- Confidence + ambiguity signaling model
- Local known-role label provenance in action output
- Per-action fingerprint emission

## v1.0.0-rc.1 (2026-04-02)

This release-candidate pass focuses on public-facing polish and canonical artifacts.

### Highlights

- Locked canonical artifacts now exist for release-facing docs and demos:
  - `examples/locked/safe-multisend-upgrade.review.md`
  - `examples/locked/squads-upgrade-bundle.review.md`
  - `examples/locked/safe-review.contract.json`
  - `examples/locked/squads-review.contract.json`
  - `examples/locked/README.md`
- Stable output contract documentation added:
  - `OUTPUT_CONTRACT.md` (confidence semantics, trust cues, fingerprints, escalation behavior)
- Packaging/release-readiness checklist added:
  - `PUBLIC_RELEASE_CHECKLIST.md`
- Onboarding/docs updated to point at locked artifacts and contract docs:
  - `README.md`
  - `QUICKSTART.md`
  - `DEMO.md`
  - `ROADMAP.md`

### What is stable in RC

- Safe + Squads local file review flows
- Markdown + JSON report rendering
- Confidence + ambiguity signaling model
- Local known-role label provenance in action output
- Per-action fingerprint emission

### Remaining before public v1

1. Snapshot-lock canonical markdown/JSON outputs in CI (including blocked-confidence fixtures).
2. Finalize public licensing/distribution metadata and include `LICENSE`.
3. Run clean-environment quickstart verification and publish final v1 notes/tag.

