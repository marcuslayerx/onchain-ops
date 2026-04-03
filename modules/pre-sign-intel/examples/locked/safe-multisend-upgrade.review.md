# Safe proposal for 0xA11CE0000000000000000000000000000000SAFE: sensitive action(s) require elevated review

_Locked canonical markdown snapshot from `tests/fixtures/safe_multisend_upgrade.json`._

> Quick verdict: **review carefully before signing**

## Review overview
- Source: `safe`
- Source id: `0xsafe-multisend-upgrade`
- Account: `0xA11CE0000000000000000000000000000000SAFE`
- Network: `1`
- Actions parsed: **3**
- Risk findings: **4** (2 high, 2 medium)
- Ambiguity signals: **2**
- Confidence: **medium** (67/100)

## Summary
safe proposal on 1 for 0xA11CE0000000000000000000000000000000SAFE expands into 3 action(s): 1 governance, 1 transfer, 1 upgrade.

## Signer trust guidance
- Confidence rationale: Confidence is medium (67/100): signer review still depends on resolving 2 ambiguity signal(s): BATCH_REVIEW_REQUIRED, UPGRADE_TRUST_UNVERIFIED.
- Signing guidance: Use this report as a starting point only; manually verify sensitive targets, decoded intent, and execution ordering before signing.
- Review stance: Treat this as a control-plane review, not a routine spend: 2 sensitive action(s) need named-human verification.

## Reviewer notes
- Primary Safe method: multiSend.
- Asset movement was detected in the normalized action set.
- Upgradeable surface detected; implementation provenance matters here.
- Bundled actions can hide dependencies between subcalls; review sequence, not just individual steps.
- Ambiguity codes: BATCH_REVIEW_REQUIRED, UPGRADE_TRUST_UNVERIFIED

## Actions
- **A01 · upgrade** — Batched Safe subcall invoking upgradeTo on 0xProxyAdmin00000000000000000000000000000001 (target: `Example ProxyAdmin (proxy_admin) · 0xProxyAdmin00000000000000000000000000000001`)
  - Target type: `implementation_or_proxy`
  - Function: `upgradeTo`
  - Fingerprint: `upgrade|0xProxyAdmin00000000000000000000000000000001|upgradeTo|0`
  - Local label: `Example ProxyAdmin (proxy_admin)` via `fixture_example`
  - Trust cues: upgrade path touching proxy/admin surface, known proxy admin: Example ProxyAdmin, new implementation address supplied
  - Reviewer focus: Approve only after independent verification of proxy/admin ownership and new implementation provenance.
  - Related addresses: target: `Example ProxyAdmin (proxy_admin) · 0xProxyAdmin00000000000000000000000000000001` (fixture_example); new_implementation: `Example Treasury V2 Implementation (implementation_candidate) · 0xImpl000000000000000000000000000000000042` (fixture_example)
- **A02 · transfer** — Batched Safe subcall invoking transfer on 0xToken000000000000000000000000000000000001 (target: `Example Treasury Token (token_contract) · 0xToken000000000000000000000000000000000001`)
  - Target type: `token_contract`
  - Function: `transfer`
  - Fingerprint: `transfer|0xToken000000000000000000000000000000000001|transfer|0`
  - Local label: `Example Treasury Token (token_contract)` via `fixture_example`
  - Trust cues: token contract moving funds, known token contract: Example Treasury Token, recipient present in decoded params
  - Reviewer focus: Confirm recipient and amount against the off-chain request, not just the token contract.
  - Related addresses: target: `Example Treasury Token (token_contract) · 0xToken000000000000000000000000000000000001` (fixture_example); recipient: `Example Vendor Payout (recipient) · 0xVendor0000000000000000000000000000000001` (fixture_example)
  - Asset delta: out `2500000000` `0xToken000000000000000000000000000000000001`
- **A03 · governance** — Batched Safe subcall invoking castVote on 0xGovernor000000000000000000000000000000001 (target: `Example Governor (governance_contract) · 0xGovernor000000000000000000000000000000001`)
  - Target type: `governance_target`
  - Function: `castVote`
  - Fingerprint: `governance|0xGovernor000000000000000000000000000000001|castVote|0`
  - Local label: `Example Governor (governance_contract)` via `fixture_example`
  - Trust cues: governance-controlled execution surface, known governance contract: Example Governor
  - Reviewer focus: Validate proposal context and intended vote direction before signing.
  - Related addresses: target: `Example Governor (governance_contract) · 0xGovernor000000000000000000000000000000001` (fixture_example)

## Risks
- **HIGH** `SENSITIVE_PRIVILEGE_CHANGE` — Sensitive privilege or upgrade action detected: Permission changes and upgrades can permanently alter treasury control or protocol behavior.
  - Remediation: Require explicit reviewer confirmation of authority scope, implementation legitimacy, and rollback plan.
- **MEDIUM** `PARSE_CONFIDENCE_REDUCED` — Parsing confidence is reduced: The source payload is incomplete, partially decoded, or trust-sensitive, so reviewers should verify intent manually before signing.
  - Remediation: Resolve the listed ambiguity codes and verify target, calldata or instructions, and expected execution outcome against the source system.
- **MEDIUM** `GOVERNANCE_ACTION_PRESENT` — Governance action detected: Governance operations may move funds, alter protocol settings, or commit the treasury to off-chain intent that is not obvious from one payload alone.
  - Remediation: Confirm proposal context, forum links, vote intent, and downstream execution path before approval.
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
- `BATCH_REVIEW_REQUIRED` — Safe transaction expands into multiple sub-actions; review the full bundle and ordering, not just one decoded call.
- `UPGRADE_TRUST_UNVERIFIED` — Upgrade-like action detected without a trusted implementation annotation; signer must verify implementation provenance manually.
