from pre_sign_intel.cli import _report_to_markdown, build_parser
from pre_sign_intel.connectors.safe import parse_safe_transaction
from pre_sign_intel.pipeline.review import build_review_report


def test_build_parser_defaults_to_markdown() -> None:
    parser = build_parser()
    args = parser.parse_args(["safe", "payload.json"])

    assert args.source == "safe"
    assert args.input == "payload.json"
    assert args.format == "markdown"
    assert args.compact is False


def test_markdown_renderer_includes_local_label_trust_cues() -> None:
    report = build_review_report(
        parse_safe_transaction(
            {
                "safe": "0xSafe",
                "safeTxHash": "0xlabels",
                "to": "0xProxyAdmin00000000000000000000000000000001",
                "data": "0x1234",
                "dataDecoded": {"method": "upgradeTo", "parameters": []},
                "chainId": "1",
            }
        )
    )

    rendered = _report_to_markdown(report)

    assert "Local label:" in rendered
    assert "Example ProxyAdmin (proxy_admin)" in rendered
    assert "via `fixture_example`" in rendered


def test_markdown_renderer_includes_operator_sections() -> None:
    report = build_review_report(
        parse_safe_transaction(
            {
                "safe": "0xSafe",
                "safeTxHash": "0xabc",
                "to": "0xProxyAdmin",
                "data": "0x1234",
                "dataDecoded": {"method": "upgradeTo", "parameters": []},
                "chainId": "1",
            }
        )
    )

    rendered = _report_to_markdown(report)

    assert "## Review overview" in rendered
    assert "## Risks" in rendered
    assert "SENSITIVE_PRIVILEGE_CHANGE" in rendered
    assert "## Checklist" in rendered
    assert "`VERIFY_AUTHORITY_AND_ROLLBACK`" in rendered
    assert "## Signer trust guidance" in rendered
    assert "Confidence:" in rendered
    assert "## Ambiguity signals" in rendered
    assert "Local label:" in rendered


def test_markdown_compact_hides_reviewer_notes() -> None:
    report = build_review_report(
        parse_safe_transaction(
            {
                "safe": "0xSafe",
                "safeTxHash": "0xabc",
                "to": "0xRecipient",
                "value": "1",
                "chainId": "1",
            }
        )
    )

    rendered = _report_to_markdown(report, compact=True)

    assert "## Reviewer notes" not in rendered
    assert "## Actions" in rendered


def test_markdown_renderer_surfaces_blocked_confidence_and_codes() -> None:
    report = build_review_report(
        parse_safe_transaction(
            {
                "safe": "0xSafe",
                "safeTxHash": "0xblocked",
                "to": "0xMultiSend",
                "data": "0x8d80ff0a",
                "safeTxGas": "0",
                "dataDecoded": {
                    "method": "multiSend",
                    "parameters": [{"name": "transactions", "valueDecoded": "not-a-list"}],
                },
            }
        )
    )

    rendered = _report_to_markdown(report)

    assert "unresolved ambiguity blocks signer-only review" in rendered
    assert "`MULTISEND_DECODE_INCOMPLETE`" in rendered
    assert "Do not sign from this report alone" in rendered
