from __future__ import annotations

from pre_sign_intel.domain.checklist import build_checklist
from pre_sign_intel.domain.confidence import assess_confidence
from pre_sign_intel.domain.risk import evaluate_risk
from pre_sign_intel.domain.summarization import build_summary
from pre_sign_intel.models import ReviewReport, TransactionParseResult


class UnsupportedSourceError(ValueError):
    pass


def build_review_report(parsed: TransactionParseResult) -> ReviewReport:
    confidence = assess_confidence(parsed)
    summary = build_summary(parsed, confidence.level)
    findings = evaluate_risk(parsed, confidence.level)
    checklist = build_checklist(parsed, findings, confidence.level)

    return ReviewReport(
        provenance=parsed.provenance,
        intent=parsed.intent,
        actions=parsed.actions,
        summary=summary,
        risk_findings=findings,
        checklist=checklist,
        parse_warnings=parsed.warnings,
        ambiguity_signals=parsed.ambiguity_signals,
        confidence=confidence,
    )
