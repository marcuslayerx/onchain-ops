from __future__ import annotations

from pre_sign_intel.models import ActionKind, ConfidenceLevel, RiskFinding, Severity, TransactionParseResult


def evaluate_risk(parsed: TransactionParseResult, confidence_level: ConfidenceLevel) -> list[RiskFinding]:
    findings: list[RiskFinding] = []

    if parsed.ambiguity_signals:
        findings.append(
            RiskFinding(
                code="PARSE_CONFIDENCE_REDUCED",
                severity=Severity.HIGH if confidence_level in {ConfidenceLevel.LOW, ConfidenceLevel.BLOCKED} else Severity.MEDIUM,
                title="Parsing confidence is reduced",
                rationale="The source payload is incomplete, partially decoded, or trust-sensitive, so reviewers should verify intent manually before signing.",
                evidence={
                    "ambiguity_codes": [signal.code.value for signal in parsed.ambiguity_signals],
                    "warnings": parsed.warnings,
                },
                remediation="Resolve the listed ambiguity codes and verify target, calldata or instructions, and expected execution outcome against the source system.",
            )
        )

    if not parsed.actions:
        findings.append(
            RiskFinding(
                code="NO_ACTIONS_PARSED",
                severity=Severity.HIGH,
                title="No actionable operations were parsed",
                rationale="A signer cannot safely approve a transaction that has not been decomposed into reviewable actions.",
                remediation="Block approval until parsing or manual decomposition is completed.",
            )
        )
        return findings

    if any(action.kind in {ActionKind.PERMISSION_CHANGE, ActionKind.UPGRADE} for action in parsed.actions):
        findings.append(
            RiskFinding(
                code="SENSITIVE_PRIVILEGE_CHANGE",
                severity=Severity.HIGH,
                title="Sensitive privilege or upgrade action detected",
                rationale="Permission changes and upgrades can permanently alter treasury control or protocol behavior.",
                evidence={
                    "action_kinds": [action.kind.value for action in parsed.actions],
                },
                remediation="Require explicit reviewer confirmation of authority scope, implementation legitimacy, and rollback plan.",
            )
        )

    if any(action.kind is ActionKind.GOVERNANCE for action in parsed.actions):
        findings.append(
            RiskFinding(
                code="GOVERNANCE_ACTION_PRESENT",
                severity=Severity.MEDIUM,
                title="Governance action detected",
                rationale="Governance operations may move funds, alter protocol settings, or commit the treasury to off-chain intent that is not obvious from one payload alone.",
                remediation="Confirm proposal context, forum links, vote intent, and downstream execution path before approval.",
            )
        )

    transfer_actions = [action for action in parsed.actions if action.kind is ActionKind.TRANSFER]
    if transfer_actions and any(not action.asset_deltas for action in transfer_actions):
        findings.append(
            RiskFinding(
                code="TRANSFER_WITHOUT_ASSET_DETAIL",
                severity=Severity.MEDIUM,
                title="Transfer-like action lacks complete asset detail",
                rationale="A value-moving transaction was detected, but normalized asset metadata is still incomplete.",
                evidence={"transfer_targets": [action.target_address for action in transfer_actions]},
                remediation="Verify token mint/contract, amount, decimals, and recipient against the source payload or simulation output.",
            )
        )

    if len(parsed.actions) >= 3:
        findings.append(
            RiskFinding(
                code="BATCH_COMPLEXITY",
                severity=Severity.MEDIUM,
                title="Multi-action bundle increases review complexity",
                rationale="Batched transactions can hide interdependencies, ordering assumptions, and compensating actions that are easy to miss in a quick signer review.",
                evidence={"action_count": len(parsed.actions)},
                remediation="Review each sub-action in sequence and confirm the whole bundle still matches the intended operational outcome.",
            )
        )

    return findings
