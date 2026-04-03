from __future__ import annotations

from pre_sign_intel.models import ActionKind, ChecklistItem, ConfidenceLevel, RiskFinding, Severity, TransactionParseResult


def build_checklist(
    parsed: TransactionParseResult,
    findings: list[RiskFinding],
    confidence_level: ConfidenceLevel,
) -> list[ChecklistItem]:
    risk_codes = [finding.code for finding in findings]
    checklist = [
        ChecklistItem(
            code="VERIFY_PROPOSAL_CONTEXT",
            prompt="Verify the proposal origin, proposer identity, and intended operational context.",
            linked_risk_codes=_linked(risk_codes, "GOVERNANCE_ACTION_PRESENT"),
        ),
        ChecklistItem(
            code="VERIFY_DESTINATIONS_AND_ASSETS",
            prompt="Verify all destination accounts/contracts and affected assets against trusted references.",
            linked_risk_codes=_linked(risk_codes, "TRANSFER_WITHOUT_ASSET_DETAIL"),
        ),
        ChecklistItem(
            code="VERIFY_EXPECTED_OUTCOME",
            prompt="Confirm the expected post-execution outcome matches treasury or governance intent.",
            linked_risk_codes=_linked(risk_codes, "BATCH_COMPLEXITY", "PARSE_CONFIDENCE_REDUCED"),
        ),
    ]

    if parsed.ambiguity_signals:
        checklist.append(
            ChecklistItem(
                code="RESOLVE_AMBIGUITY_CODES",
                prompt="Resolve each ambiguity code before signing; the normalized summary is incomplete until the raw payload and trust assumptions are checked.",
                linked_risk_codes=_linked(risk_codes, "PARSE_CONFIDENCE_REDUCED", "NO_ACTIONS_PARSED"),
            )
        )
        checklist.append(
            ChecklistItem(
                code="MANUAL_PAYLOAD_VERIFICATION",
                prompt="Manually inspect raw calldata/instructions and confirm they match the normalized actions shown here.",
                linked_risk_codes=_linked(risk_codes, "PARSE_CONFIDENCE_REDUCED", "NO_ACTIONS_PARSED"),
            )
        )

    if any(action.kind in {ActionKind.PERMISSION_CHANGE, ActionKind.UPGRADE} for action in parsed.actions):
        checklist.append(
            ChecklistItem(
                code="VERIFY_AUTHORITY_AND_ROLLBACK",
                prompt="Validate authority scope, upgrade path, and rollback/recovery assumptions for sensitive admin actions.",
                linked_risk_codes=_linked(risk_codes, "SENSITIVE_PRIVILEGE_CHANGE"),
            )
        )

    if len(parsed.actions) > 1:
        checklist.append(
            ChecklistItem(
                code="VERIFY_BUNDLE_ORDERING",
                prompt="Review the full action ordering and confirm no subcall changes the meaning of later steps.",
                linked_risk_codes=_linked(risk_codes, "BATCH_COMPLEXITY"),
            )
        )

    if confidence_level is ConfidenceLevel.BLOCKED:
        checklist.append(
            ChecklistItem(
                code="BLOCK_SIGNER_ONLY_APPROVAL",
                prompt="Do not approve from this report alone; escalate until decode gaps and trust assumptions are explicitly resolved.",
                linked_risk_codes=_linked(risk_codes, "PARSE_CONFIDENCE_REDUCED", "NO_ACTIONS_PARSED"),
            )
        )

    if any(finding.severity is Severity.HIGH for finding in findings):
        checklist.append(
            ChecklistItem(
                code="ESCALATE_HIGH_SEVERITY_REVIEW",
                prompt="Escalate to the required secondary reviewer or incident path before approval.",
                linked_risk_codes=[finding.code for finding in findings if finding.severity is Severity.HIGH],
            )
        )

    return checklist


def _linked(risk_codes: list[str], *wanted: str) -> list[str]:
    return [code for code in risk_codes if code in wanted]
