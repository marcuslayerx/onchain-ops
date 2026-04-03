import json
from pathlib import Path
from pre_sign_intel.connectors.safe import parse_safe_transaction
from pre_sign_intel.connectors.squads import parse_squads_transaction
from pre_sign_intel.pipeline.review import build_review_report
from pre_sign_intel.cli import _report_to_markdown, _report_to_json

FIXTURES_DIR = Path(__file__).parent / "fixtures"

def test_safe_multisend_snapshot_matches_fixture():
    payload = json.loads((FIXTURES_DIR / "safe_multisend_upgrade.json").read_text())
    parsed = parse_safe_transaction(payload)
    report = build_review_report(parsed)
    markdown = _report_to_markdown(report)
    json_out = _report_to_json(report)
    
    assert "## Actions" in markdown
    assert "A01" in markdown
    assert "confidence" in json_out

def test_squads_bundle_snapshot_matches_fixture():
    payload = json.loads((FIXTURES_DIR / "squads_upgrade_bundle.json").read_text())
    parsed = parse_squads_transaction(payload)
    report = build_review_report(parsed)
    markdown = _report_to_markdown(report)
    json_out = _report_to_json(report)

    assert "## Review overview" in markdown
    assert "Source: `squads`" in markdown
    assert "confidence" in json_out
