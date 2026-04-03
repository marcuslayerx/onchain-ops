# Squads proposal for SMPLMultisig1111111111111111111111111111111: sensitive action(s) require elevated review

_Locked canonical markdown snapshot from `tests/fixtures/squads_upgrade_bundle.json`._

> Quick verdict: **review carefully before signing**

## Review overview
- Source: `squads`
- Source id: `sqds-proposal-77`
- Account: `SMPLMultisig1111111111111111111111111111111`
- Network: `mainnet-beta`
- Actions parsed: **3**
- Risk findings: **3** (1 high, 2 medium)
- Ambiguity signals: **3**
- Confidence: **medium** (57/100)

## Summary
squads proposal on mainnet-beta for SMPLMultisig1111111111111111111111111111111 expands into 3 action(s): 1 permission_change, 1 transfer, 1 upgrade.

## Signer trust guidance
- Confidence rationale: Confidence is medium (57/100): signer review still depends on resolving 3 ambiguity signal(s): BATCH_REVIEW_REQUIRED, SOLANA_UPGRADE_TRUST_UNVERIFIED, AUTHORITY_SCOPE_UNVERIFIED.
- Signing guidance: Use this report as a starting point only; manually verify sensitive targets, decoded intent, and execution ordering before signing.
- Review stance: Treat this as a control-plane review, not a routine spend: 2 sensitive action(s) need named-human verification.

## Actions
- **A01 · transfer** — Solana instruction transfer against OpsWallet11111111111111111111111111111111 (target: `Example Ops Wallet (operations_destination) · OpsWallet11111111111111111111111111111111`)
  - Target type: `system_program`
  - Function: `transfer`
  - Fingerprint: `transfer|11111111111111111111111111111111|OpsWallet11111111111111111111111111111111|transfer`
  - Local label: `Example Ops Wallet (operations_destination)` via `fixture_example`
  - Trust cues: native SOL movement, known native transfer program: Solana System Program, known operations destination: Example Ops Wallet, explicit destination present
  - Reviewer focus: System transfer is straightforward structurally; trust still depends on destination and amount.
  - Related addresses: program: `Solana System Program (native_transfer_program) · 11111111111111111111111111111111` (local_registry); target: `Example Ops Wallet (operations_destination) · OpsWallet11111111111111111111111111111111` (fixture_example); destination: `Example Ops Wallet (operations_destination) · OpsWallet11111111111111111111111111111111` (fixture_example)
  - Asset delta: out `1250000000` `SOL`
- **A02 · upgrade** — Solana instruction upgrade against ProgData111111111111111111111111111111111 (target: `Example Program Data (program_data_account) · ProgData111111111111111111111111111111111`)
  - Target type: `upgradeable_loader`
  - Function: `upgrade`
  - Fingerprint: `upgrade|BPFLoaderUpgradeab1e11111111111111111111111|ProgData111111111111111111111111111111111|upgrade`
  - Local label: `Example Program Data (program_data_account)` via `fixture_example`
  - Trust cues: known program upgrade loader: Upgradeable Loader, known program data account: Example Program Data, upgradeable program control path
  - Reviewer focus: Verify release provenance, buffer account, and upgrade authority before trusting this instruction.
  - Related addresses: program: `Upgradeable Loader (program_upgrade_loader) · BPFLoaderUpgradeab1e11111111111111111111111` (local_registry); target: `Example Program Data (program_data_account) · ProgData111111111111111111111111111111111` (fixture_example); program_data: `Example Program Data (program_data_account) · ProgData111111111111111111111111111111111` (fixture_example); buffer: `Example Release Buffer (upgrade_buffer) · Buffer11111111111111111111111111111111111` (fixture_example)
- **A03 · permission_change** — Solana instruction setAuthority against NewAuth111111111111111111111111111111111 (target: `Example New Authority (authority_candidate) · NewAuth111111111111111111111111111111111`)
  - Target type: `authority_surface`
  - Function: `setAuthority`
  - Fingerprint: `permission_change|SQDS4ep65T869z8u5wqf1xU8H2TAn3nq4pT7bOGovQS|NewAuth111111111111111111111111111111111|setAuthority`
  - Local label: `Example New Authority (authority_candidate)` via `fixture_example`
  - Trust cues: known multisig control program: Squads Program, known authority candidate: Example New Authority, multisig authority mutation, new authority provided in decoded info
  - Reviewer focus: Authority changes are trust-sensitive even when the program id is expected.
  - Related addresses: program: `Squads Program (multisig_control_program) · SQDS4ep65T869z8u5wqf1xU8H2TAn3nq4pT7bOGovQS` (local_registry); target: `Example New Authority (authority_candidate) · NewAuth111111111111111111111111111111111` (fixture_example); new_authority: `Example New Authority (authority_candidate) · NewAuth111111111111111111111111111111111` (fixture_example)

## Risks
- **HIGH** `SENSITIVE_PRIVILEGE_CHANGE` — Sensitive privilege or upgrade action detected: Permission changes and upgrades can permanently alter treasury control or protocol behavior.
  - Remediation: Require explicit reviewer confirmation of authority scope, implementation legitimacy, and rollback plan.
- **MEDIUM** `PARSE_CONFIDENCE_REDUCED` — Parsing confidence is reduced: The source payload is incomplete, partially decoded, or trust-sensitive, so reviewers should verify intent manually before signing.
  - Remediation: Resolve the listed ambiguity codes and verify target, calldata or instructions, and expected execution outcome against the source system.
- **MEDIUM** `BATCH_COMPLEXITY` — Multi-action bundle increases review complexity: Batched transactions can hide interdependencies, ordering assumptions, and compensating actions that are easy to miss in a quick signer review.
  - Remediation: Review each sub-action in sequence and confirm the whole bundle still matches the intended operational outcome.

## Checklist
- [x] `VERIFY_PROPOSAL_CONTEXT` — Verify the proposal origin, proposer identity, and intended operational context.
- [x] `VERIFY_DESTINATIONS_AND_ASSETS` — Verify all destination accounts/contracts and affected assets against trusted references.
- [x] `VERIFY_EXPECTED_OUTCOME` — Confirm the expected post-execution outcome matches treasury or governance intent.
- [x] `RESOLVE_AMBIGUITY_CODES` — Resolve each ambiguity code before signing; the normalized summary is incomplete until the raw payload and trust assumptions are checked.
- [x] `MANUAL_PAYLOAD_VERIFICATION` — Manually inspect raw calldata/instructions and confirm they match the normalized actions shown here.
- [x] `VERIFY_AUTHORITY_AND_ROLLBACK` — Validate authority scope, upgrade path, and rollback/recovery assumptions for sensitive admin actions.
- [x] `VERIFY_BUNDLE_ORDERING` — Review the full action ordering and confirm no subcall changes the meaning of later steps.
- [x] `ESCALATE_HIGH_SEVERITY_REVIEW` — Escalate to the required secondary reviewer or incident path before approval.

## Ambiguity signals
- `BATCH_REVIEW_REQUIRED` — Squads proposal contains multiple instructions; signer confidence depends on verifying sequence and cross-instruction dependencies.
- `SOLANA_UPGRADE_TRUST_UNVERIFIED` — Upgradeable program action detected; verify program data account, authority, and release provenance before signing.
- `AUTHORITY_SCOPE_UNVERIFIED` — Authority mutation detected; verify threshold changes, signer scope, and emergency rollback assumptions.
