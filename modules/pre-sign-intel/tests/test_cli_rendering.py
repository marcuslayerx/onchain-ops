import json
from pathlib import Path

from pre_sign_intel.cli import _report_to_markdown, _report_to_json, _write_confirmation
from pre_sign_intel.connectors.safe import parse_safe_transaction
from pre_sign_intel.pipeline.review import build_review_report


FIXTURES = Path(__file__).parent / "fixtures"


def _load_fixture(name: str) -> dict[str, object]:
    return json.loads((FIXTURES / name).read_text())


def test_markdown_render_includes_quick_verdict_and_target_type() -> None:
    parsed = parse_safe_transaction(_load_fixture("safe_multisend_upgrade.json"))
    report = build_review_report(parsed)

    rendered = _report_to_markdown(report)

    assert "> Quick verdict:" in rendered
    assert "Target type:" in rendered
    assert "## Ambiguity signals" in rendered


def test_json_render_keeps_structured_confidence() -> None:
    parsed = parse_safe_transaction(_load_fixture("safe_multisend_upgrade.json"))
    report = build_review_report(parsed)

    rendered = _report_to_json(report)
    payload = json.loads(rendered)

    assert payload["confidence"]["level"] in {"high", "medium", "low", "blocked"}
    assert "ambiguity_signals" in payload


def test_write_confirmation_is_human_readable() -> None:
    parsed = parse_safe_transaction(_load_fixture("safe_multisend_upgrade.json"))
    report = build_review_report(parsed)

    message = _write_confirmation(report, Path("out/review.json"), "json")

    assert "Saved json review" in message
    assert "ambiguity signal(s)" in message
    assert "confidence" in message
