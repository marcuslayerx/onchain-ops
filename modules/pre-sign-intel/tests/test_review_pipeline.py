import json
from pathlib import Path

from pre_sign_intel.connectors.safe import parse_safe_transaction
from pre_sign_intel.connectors.squads import parse_squads_transaction
from pre_sign_intel.models import ActionKind, AmbiguityCode, ConfidenceLevel, SourceSystem
from pre_sign_intel.pipeline.review import build_review_report


FIXTURES = Path(__file__).parent / "fixtures"


def _load_fixture(name: str) -> dict[str, object]:
    return json.loads((FIXTURES / name).read_text())


def test_safe_review_pipeline_builds_report() -> None:
    parsed = parse_safe_transaction(
        {
            "safe": "0xSafe",
            "safeTxHash": "0xabc",
            "to": "0xTarget",
            "value": "0",
            "data": "0x1234",
            "chainId": "1",
        }
    )

    report = build_review_report(parsed)

    assert report.provenance.source_system is SourceSystem.SAFE
    assert report.summary.headline
    assert report.actions
    assert report.checklist
    assert report.confidence is not None


def test_squads_review_pipeline_surfaces_parse_warning() -> None:
    parsed = parse_squads_transaction(
        {
            "multisig": "Squads111",
            "proposalId": "proposal-1",
            "cluster": "mainnet-beta",
            "instructions": [],
        }
    )

    report = build_review_report(parsed)

    assert report.provenance.source_system is SourceSystem.SQUADS
    assert report.parse_warnings
    assert any(finding.code == "PARSE_CONFIDENCE_REDUCED" for finding in report.risk_findings)
    assert report.confidence is not None
    assert report.confidence.level is ConfidenceLevel.BLOCKED


def test_safe_multisend_fixture_expands_sensitive_actions() -> None:
    parsed = parse_safe_transaction(_load_fixture("safe_multisend_upgrade.json"))
    report = build_review_report(parsed)

    assert len(report.actions) == 3
    assert {action.kind for action in report.actions} == {
        ActionKind.UPGRADE,
        ActionKind.TRANSFER,
        ActionKind.GOVERNANCE,
    }
    assert any(finding.code == "SENSITIVE_PRIVILEGE_CHANGE" for finding in report.risk_findings)
    assert any(item.code == "VERIFY_BUNDLE_ORDERING" for item in report.checklist)
    assert report.confidence is not None
    assert report.confidence.level in {ConfidenceLevel.LOW, ConfidenceLevel.MEDIUM}
    assert AmbiguityCode.BATCH_REVIEW_REQUIRED in {signal.code for signal in report.ambiguity_signals}


def test_squads_fixture_marks_upgrade_bundle_complexity() -> None:
    parsed = parse_squads_transaction(_load_fixture("squads_upgrade_bundle.json"))
    report = build_review_report(parsed)

    assert len(report.actions) == 3
    assert any(action.kind is ActionKind.UPGRADE for action in report.actions)
    assert any(finding.code == "BATCH_COMPLEXITY" for finding in report.risk_findings)
    assert any(item.code == "VERIFY_AUTHORITY_AND_ROLLBACK" for item in report.checklist)
    assert report.confidence is not None
    assert AmbiguityCode.SOLANA_UPGRADE_TRUST_UNVERIFIED in {signal.code for signal in report.ambiguity_signals}


def test_ambiguous_safe_fixture_blocks_signer_only_review() -> None:
    parsed = parse_safe_transaction(_load_fixture("safe_multisend_ambiguous.json"))
    report = build_review_report(parsed)

    assert report.confidence is not None
    assert report.confidence.level is ConfidenceLevel.BLOCKED
    assert report.summary.headline.endswith("unresolved ambiguity blocks signer-only review")
    assert AmbiguityCode.MULTISEND_DECODE_INCOMPLETE in {signal.code for signal in report.ambiguity_signals}
    assert any(item.code == "BLOCK_SIGNER_ONLY_APPROVAL" for item in report.checklist)


def test_partial_squads_fixture_tracks_structured_ambiguity() -> None:
    parsed = parse_squads_transaction(_load_fixture("squads_partial_decode.json"))
    report = build_review_report(parsed)

    assert report.confidence is not None
    assert report.confidence.level is ConfidenceLevel.BLOCKED
    assert {signal.code for signal in report.ambiguity_signals} >= {
        AmbiguityCode.INSTRUCTION_PARTIAL_DECODE,
        AmbiguityCode.INSTRUCTION_SKIPPED,
    }
    assert any(finding.code == "PARSE_CONFIDENCE_REDUCED" for finding in report.risk_findings)
