from pre_sign_intel.connectors.safe import parse_safe_transaction
from pre_sign_intel.models import ActionKind, AmbiguityCode


def test_safe_known_roles_registry_enriches_multisend_fixture_addresses() -> None:
    parsed = parse_safe_transaction(
        {
            "safe": "0xSafe",
            "safeTxHash": "0xmulti-labeled",
            "to": "0xA238CBeb142c10Ef7Ad8442C6D1f9E89e07e7761",
            "data": "0x8d80ff0a",
            "dataDecoded": {
                "method": "multiSend",
                "parameters": [
                    {
                        "name": "transactions",
                        "valueDecoded": [
                            {
                                "operation": 0,
                                "to": "0xProxyAdmin00000000000000000000000000000001",
                                "value": "0",
                                "dataDecoded": {
                                    "method": "upgradeTo",
                                    "parameters": [
                                        {
                                            "name": "newImplementation",
                                            "value": "0xImpl000000000000000000000000000000000042",
                                        }
                                    ],
                                },
                            }
                        ],
                    }
                ],
            },
        }
    )

    action = parsed.actions[0]
    assert action.metadata["known_target"]["name"] == "Example ProxyAdmin"
    assert "known proxy admin: Example ProxyAdmin" in action.metadata["role_hints"]
    assert action.metadata["target_display"].startswith("Example ProxyAdmin (proxy_admin)")
    assert action.metadata["related_addresses"][1]["label"] == "Example Treasury V2 Implementation (implementation_candidate)"


def test_safe_approve_is_classified_as_permission_change_with_warning() -> None:
    parsed = parse_safe_transaction(
        {
            "safe": "0xSafe",
            "safeTxHash": "0xapprove",
            "to": "0xToken",
            "data": "0xdeadbeef",
            "dataDecoded": {
                "method": "approve",
                "parameters": [
                    {"name": "spender", "value": "0xSpender"},
                    {"name": "value", "value": "5000000"},
                ],
            },
        }
    )

    assert len(parsed.actions) == 1
    assert parsed.actions[0].kind is ActionKind.PERMISSION_CHANGE
    assert parsed.actions[0].asset_deltas[0].direction == "approval"
    assert any(signal.code is AmbiguityCode.ALLOWANCE_INTENT for signal in parsed.ambiguity_signals)


def test_safe_multisend_without_entries_emits_ambiguity_warning() -> None:
    parsed = parse_safe_transaction(
        {
            "safe": "0xSafe",
            "safeTxHash": "0xmulti",
            "to": "0xMultiSend",
            "data": "0x8d80ff0a",
            "dataDecoded": {
                "method": "multiSend",
                "parameters": [{"name": "transactions", "valueDecoded": "not-a-list"}],
            },
        }
    )

    assert parsed.actions[0].kind is ActionKind.CONTRACT_CALL
    assert any(signal.code is AmbiguityCode.MULTISEND_DECODE_INCOMPLETE for signal in parsed.ambiguity_signals)


def test_safe_methodless_data_emits_ambiguous_contract_warning() -> None:
    parsed = parse_safe_transaction(
        {
            "safe": "0xSafe",
            "safeTxHash": "0xraw",
            "to": "0xTarget",
            "data": "0x1234",
            "dataDecoded": {"parameters": []},
        }
    )

    assert parsed.actions[0].kind is ActionKind.CONTRACT_CALL
    assert any(signal.code is AmbiguityCode.ACTION_DECODE_INCOMPLETE for signal in parsed.ambiguity_signals)
