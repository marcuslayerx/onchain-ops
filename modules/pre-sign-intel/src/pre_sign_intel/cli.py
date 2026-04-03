from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from pre_sign_intel.connectors.safe import parse_safe_transaction
from pre_sign_intel.connectors.squads import parse_squads_transaction
from pre_sign_intel.models import Severity
from pre_sign_intel.pipeline.review import build_review_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pre-sign-intel",
        description="Generate a signer-facing review artifact from a Safe or Squads payload.",
        epilog=(
            "Examples:\n"
            "  pre-sign-intel safe tests/fixtures/safe_multisend_upgrade.json\n"
            "  pre-sign-intel safe tests/fixtures/safe_multisend_upgrade.json --compact\n"
            "  pre-sign-intel squads tests/fixtures/squads_upgrade_bundle.json --format json --output review.json"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("source", choices=["safe", "squads"], help="Source payload type.")
    parser.add_argument("input", help="Path to a JSON payload file.")
    parser.add_argument(
        "--format",
        choices=["markdown", "json"],
        default="markdown",
        help="Output format for the review artifact.",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Render a shortened markdown report (markdown format only).",
    )
    parser.add_argument(
        "--output",
        help="Write the rendered report to a file instead of stdout.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    payload_path = Path(args.input)
    if args.compact and args.format != "markdown":
        parser.error("--compact can only be used with --format markdown")

    try:
        payload = json.loads(payload_path.read_text())
    except FileNotFoundError:
        print(f"error: input file not found: {payload_path}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(
            f"error: could not parse JSON from {payload_path} (line {exc.lineno}, column {exc.colno})",
            file=sys.stderr,
        )
        return 2

    if args.source == "safe":
        parsed = parse_safe_transaction(payload)
    else:
        parsed = parse_squads_transaction(payload)

    report = build_review_report(parsed)

    if args.format == "json":
        rendered = _report_to_json(report)
    else:
        rendered = _report_to_markdown(report, compact=args.compact)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(rendered + ("" if rendered.endswith("\n") else "\n"))
        print(_write_confirmation(report, output_path, args.format))
    else:
        print(rendered)

    return 0


def _write_confirmation(report: Any, output_path: Path, output_format: str) -> str:
    confidence = report.confidence
    status = f"{confidence.level.value} confidence ({confidence.score}/100)" if confidence else "unknown confidence"
    return (
        f"Saved {output_format} review for {report.provenance.source_system.value} proposal "
        f"`{report.provenance.source_id}` to {output_path} · {len(report.actions)} action(s), "
        f"{len(report.risk_findings)} risk finding(s), {len(report.ambiguity_signals)} ambiguity signal(s), {status}."
    )


def _report_to_json(report: Any) -> str:
    return json.dumps(_as_dict(report), indent=2, sort_keys=True)


def _report_to_markdown(report: Any, compact: bool = False) -> str:
    risk_rollup = _risk_rollup(report)
    warning_lines = [f"- `{signal.code.value}` — {signal.message}" for signal in report.ambiguity_signals] or ["- None"]

    confidence = report.confidence
    quick_verdict = _quick_verdict(confidence.level.value if confidence else "unknown", len(report.actions), len(report.ambiguity_signals))
    header_lines = [
        f"# {report.summary.headline}",
        "",
        f"> Quick verdict: **{quick_verdict}**",
        "",
        "## Review overview",
        f"- Source: `{report.provenance.source_system.value}`",
        f"- Source id: `{report.provenance.source_id}`",
        f"- Account: `{report.intent.account_address}`",
        f"- Network: `{report.intent.network or 'unknown'}`",
        f"- Actions parsed: **{len(report.actions)}**",
        f"- Risk findings: **{len(report.risk_findings)}** ({risk_rollup})",
        f"- Ambiguity signals: **{len(report.ambiguity_signals)}**",
        f"- Confidence: **{confidence.level.value}** ({confidence.score}/100)",
        "",
        "## Summary",
        report.summary.short_explanation,
        "",
        "## Signer trust guidance",
        f"- Confidence rationale: {confidence.rationale}",
        f"- Signing guidance: {confidence.signer_guidance}",
        f"- Review stance: {_review_stance(report)}",
    ]

    if not compact and report.summary.reviewer_notes:
        header_lines.extend(["", "## Reviewer notes", *[f"- {note}" for note in report.summary.reviewer_notes]])

    action_lines = _format_actions(report.actions, compact=compact)
    risk_lines = _format_risks(report.risk_findings, compact=compact)
    checklist_lines = _format_checklist(report.checklist)

    sections = [
        *header_lines,
        "",
        "## Actions",
        *action_lines,
        "",
        "## Risks",
        *risk_lines,
        "",
        "## Checklist",
        *checklist_lines,
        "",
        "## Ambiguity signals",
        *warning_lines,
    ]

    return "\n".join(sections)


def _format_actions(actions: list[Any], compact: bool) -> list[str]:
    if not actions:
        return ["- No actions parsed."]

    lines: list[str] = []
    for idx, action in enumerate(actions, start=1):
        target_display = action.metadata.get("target_display") or action.target_address
        base = f"- **A{idx:02d} · {action.kind.value}** — {action.description}"
        if target_display:
            base += f" (target: `{target_display}`)"
        lines.append(base)

        trust_hint = action.metadata.get("target_trust_hint")
        role_hints = action.metadata.get("role_hints") or []
        fingerprint = action.metadata.get("action_fingerprint")
        related_addresses = action.metadata.get("related_addresses") or []

        if compact:
            if role_hints:
                lines.append(f"  - Trust cues: {', '.join(role_hints[:3])}")
            if trust_hint:
                lines.append(f"  - Reviewer focus: {trust_hint}")
            continue

        if action.target_label:
            lines.append(f"  - Target type: `{action.target_label}`")
        if action.function_signature:
            lines.append(f"  - Function: `{action.function_signature}`")
        known_target = action.metadata.get("known_target") or action.metadata.get("known_program")
        if fingerprint:
            lines.append(f"  - Fingerprint: `{fingerprint}`")
        if known_target:
            label_source = known_target.get("source", "local_registry")
            lines.append(
                f"  - Local label: `{known_target.get('display_name', known_target.get('name', 'known target'))}` via `{label_source}`"
            )
        else:
            lines.append("  - Local label: none (raw target only)")
        if role_hints:
            lines.append(f"  - Trust cues: {', '.join(role_hints)}")
        if trust_hint:
            lines.append(f"  - Reviewer focus: {trust_hint}")
        if related_addresses:
            rendered_related = "; ".join(_render_related_address(item) for item in related_addresses[:6])
            lines.append(f"  - Related addresses: {rendered_related}")
        if action.value_display not in (None, "0"):
            lines.append(f"  - Value: `{action.value_display}`")
        if action.asset_deltas:
            for delta in action.asset_deltas:
                asset = delta.asset_symbol or (delta.asset_address or "unknown_asset")
                amount = delta.amount_display or delta.raw_amount or "unknown_amount"
                lines.append(f"  - Asset delta: {delta.direction} `{amount}` `{asset}`")

    return lines


def _render_related_address(item: dict[str, Any]) -> str:
    role = item.get("role", "address")
    address = item.get("address", "unknown")
    label = item.get("label")
    source = item.get("source")
    if label and source:
        return f"{role}: `{label} · {address}` ({source})"
    if label:
        return f"{role}: `{label} · {address}`"
    return f"{role}: `{address}`"


def _format_risks(findings: list[Any], compact: bool) -> list[str]:
    if not findings:
        return ["- No explicit risk findings emitted."]

    lines: list[str] = []
    for finding in findings:
        lines.append(
            f"- **{finding.severity.value.upper()}** `{finding.code}` — {finding.title}: {finding.rationale}"
        )
        if not compact and finding.remediation:
            lines.append(f"  - Remediation: {finding.remediation}")
    return lines


def _format_checklist(items: list[Any]) -> list[str]:
    if not items:
        return ["- No checklist items emitted."]

    lines: list[str] = []
    for item in items:
        linked = f" (links: {', '.join(item.linked_risk_codes)})" if item.linked_risk_codes else ""
        lines.append(f"- [{'x' if item.required else ' '}] `{item.code}` — {item.prompt}{linked}")
    return lines


def _risk_rollup(report: Any) -> str:
    if not report.risk_findings:
        return "none"
    counts = Counter(finding.severity for finding in report.risk_findings)
    ordered = [Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW]
    rendered = [f"{counts[sev]} {sev.value}" for sev in ordered if counts.get(sev)]
    return ", ".join(rendered) if rendered else "none"


def _quick_verdict(confidence_level: str, action_count: int, ambiguity_count: int) -> str:
    if confidence_level == "blocked":
        return "do not sign from this report alone"
    if confidence_level == "low":
        return "manual cross-check required before signing"
    if action_count > 1 or ambiguity_count > 0:
        return "review carefully before signing"
    return "usable as a structured review aid"


def _review_stance(report: Any) -> str:
    sensitive = sum(1 for action in report.actions if action.kind.value in {"upgrade", "permission_change", "governance"})
    if report.confidence.level.value == "blocked":
        return "Escalate immediately: unresolved decode/trust gaps mean this report is not sufficient for signer approval."
    if sensitive:
        return f"Treat this as a control-plane review, not a routine spend: {sensitive} sensitive action(s) need named-human verification."
    if report.ambiguity_signals:
        return "Usable for triage only until the listed ambiguity signals are resolved."
    return "Reasonable first-pass signer artifact, assuming destination trust and off-chain intent are confirmed separately."


def _as_dict(value: Any) -> Any:
    if hasattr(value, "__dataclass_fields__"):
        return {key: _as_dict(getattr(value, key)) for key in value.__dataclass_fields__}
    if isinstance(value, list):
        return [_as_dict(item) for item in value]
    if isinstance(value, dict):
        return {key: _as_dict(item) for key, item in value.items()}
    if hasattr(value, "value"):
        return value.value
    return value


if __name__ == "__main__":
    raise SystemExit(main())
