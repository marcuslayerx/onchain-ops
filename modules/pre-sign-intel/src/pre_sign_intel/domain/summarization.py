from __future__ import annotations

from collections import Counter

from pre_sign_intel.models import ActionKind, ConfidenceLevel, Summary, TransactionParseResult


SENSITIVE_KINDS = {ActionKind.PERMISSION_CHANGE, ActionKind.UPGRADE, ActionKind.GOVERNANCE}


def build_summary(parsed: TransactionParseResult, confidence_level: ConfidenceLevel) -> Summary:
    action_count = len(parsed.actions)
    kind_counts = Counter(action.kind for action in parsed.actions)
    dominant_kinds = ", ".join(
        f"{count} {kind.value}" for kind, count in sorted(kind_counts.items(), key=lambda item: item[0].value)
    ) or "no parsed operations"

    headline = _build_headline(parsed, action_count, confidence_level)
    short_explanation = (
        f"{parsed.provenance.source_system.value} proposal on {parsed.intent.network or 'unknown network'} "
        f"for {parsed.intent.account_address} expands into {action_count} action(s): {dominant_kinds}."
    )

    reviewer_notes: list[str] = []
    if parsed.intent.summary_hint:
        reviewer_notes.append(parsed.intent.summary_hint)
    reviewer_notes.extend(_action_notes(parsed))
    if parsed.ambiguity_signals:
        reviewer_notes.append(
            "Ambiguity codes: " + ", ".join(signal.code.value for signal in parsed.ambiguity_signals)
        )
    reviewer_notes.extend(parsed.warnings)

    return Summary(
        headline=headline,
        short_explanation=short_explanation,
        reviewer_notes=reviewer_notes,
    )


def _build_headline(
    parsed: TransactionParseResult, action_count: int, confidence_level: ConfidenceLevel
) -> str:
    if confidence_level is ConfidenceLevel.BLOCKED:
        return f"{parsed.intent.title}: unresolved ambiguity blocks signer-only review"
    if action_count == 0:
        return f"{parsed.intent.title}: no actions parsed"
    if any(action.kind in SENSITIVE_KINDS for action in parsed.actions):
        return f"{parsed.intent.title}: sensitive action(s) require elevated review"
    if action_count > 1:
        return f"{parsed.intent.title}: batched action bundle requires review"
    return f"{parsed.intent.title}: 1 action requires review"


def _action_notes(parsed: TransactionParseResult) -> list[str]:
    notes: list[str] = []
    if any(action.asset_deltas for action in parsed.actions):
        notes.append("Asset movement was detected in the normalized action set.")
    if any(action.kind is ActionKind.UPGRADE for action in parsed.actions):
        notes.append("Upgradeable surface detected; implementation provenance matters here.")
    if any(action.kind is ActionKind.PERMISSION_CHANGE for action in parsed.actions):
        notes.append("Authority-changing action detected; verify signer threshold and scope carefully.")
    if len(parsed.actions) > 1:
        notes.append("Bundled actions can hide dependencies between subcalls; review sequence, not just individual steps.")
    return notes
