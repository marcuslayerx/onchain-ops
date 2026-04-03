from __future__ import annotations

from pre_sign_intel.models import (
    ActionKind,
    AmbiguityCode,
    ConfidenceAssessment,
    ConfidenceLevel,
    TransactionParseResult,
)


PENALTIES = {
    AmbiguityCode.MISSING_TARGET: 20,
    AmbiguityCode.MISSING_DECODE: 30,
    AmbiguityCode.ZERO_GAS_CONTEXT: 5,
    AmbiguityCode.ALREADY_EXECUTED: 5,
    AmbiguityCode.BATCH_REVIEW_REQUIRED: 8,
    AmbiguityCode.MULTISEND_DECODE_INCOMPLETE: 40,
    AmbiguityCode.UPGRADE_TRUST_UNVERIFIED: 20,
    AmbiguityCode.ALLOWANCE_INTENT: 10,
    AmbiguityCode.ACTION_DECODE_INCOMPLETE: 25,
    AmbiguityCode.NO_INSTRUCTIONS: 35,
    AmbiguityCode.INSTRUCTION_SKIPPED: 15,
    AmbiguityCode.INSTRUCTION_PARTIAL_DECODE: 25,
    AmbiguityCode.SOLANA_UPGRADE_TRUST_UNVERIFIED: 20,
    AmbiguityCode.AUTHORITY_SCOPE_UNVERIFIED: 10,
}


def assess_confidence(parsed: TransactionParseResult) -> ConfidenceAssessment:
    score = 100
    codes = [signal.code for signal in parsed.ambiguity_signals]

    for code in codes:
        score -= PENALTIES.get(code, 0)

    if not parsed.actions:
        score = min(score, 15)
    if any(action.kind in {ActionKind.UPGRADE, ActionKind.PERMISSION_CHANGE} for action in parsed.actions):
        score -= 5

    score = max(0, min(100, score))
    level = _level_for(score, parsed)

    rationale = _build_rationale(parsed, level, score)
    signer_guidance = _build_guidance(level, parsed)
    return ConfidenceAssessment(level=level, score=score, rationale=rationale, signer_guidance=signer_guidance)


def _level_for(score: int, parsed: TransactionParseResult) -> ConfidenceLevel:
    blocked_codes = {
        AmbiguityCode.MULTISEND_DECODE_INCOMPLETE,
        AmbiguityCode.MISSING_DECODE,
        AmbiguityCode.NO_INSTRUCTIONS,
        AmbiguityCode.INSTRUCTION_PARTIAL_DECODE,
        AmbiguityCode.INSTRUCTION_SKIPPED,
    }
    if not parsed.actions or any(signal.code in blocked_codes for signal in parsed.ambiguity_signals):
        return ConfidenceLevel.BLOCKED
    if score >= 80:
        return ConfidenceLevel.HIGH
    if score >= 55:
        return ConfidenceLevel.MEDIUM
    if score >= 30:
        return ConfidenceLevel.LOW
    return ConfidenceLevel.BLOCKED


def _build_rationale(parsed: TransactionParseResult, level: ConfidenceLevel, score: int) -> str:
    if not parsed.ambiguity_signals:
        return f"Confidence is {level.value} ({score}/100): decoded actions cover the payload without explicit ambiguity signals."

    codes = ", ".join(signal.code.value for signal in parsed.ambiguity_signals[:4])
    suffix = "" if len(parsed.ambiguity_signals) <= 4 else ", ..."
    return (
        f"Confidence is {level.value} ({score}/100): signer review still depends on resolving "
        f"{len(parsed.ambiguity_signals)} ambiguity signal(s): {codes}{suffix}."
    )


def _build_guidance(level: ConfidenceLevel, parsed: TransactionParseResult) -> str:
    if level is ConfidenceLevel.HIGH:
        return "Safe to use as a structured review aid, but still confirm proposer intent and destination trust before signing."
    if level is ConfidenceLevel.MEDIUM:
        return "Use this report as a starting point only; manually verify sensitive targets, decoded intent, and execution ordering before signing."
    if level is ConfidenceLevel.LOW:
        return "Do not rely on the normalized summary alone. Cross-check raw calldata/instructions and trusted change-management context before signing."
    return "Do not sign from this report alone. Block approval until raw payload details, decode gaps, or trust assumptions are resolved by a human reviewer."
