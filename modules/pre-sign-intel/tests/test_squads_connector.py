from pre_sign_intel.connectors.squads import parse_squads_transaction
from pre_sign_intel.models import ActionKind, AmbiguityCode


def test_squads_known_roles_registry_enriches_program_and_target_labels() -> None:
    parsed = parse_squads_transaction(
        {
            "multisig": "SqMultisig",
            "proposalId": "p-known",
            "instructions": [
                {
                    "programId": "BPFLoaderUpgradeab1e11111111111111111111111",
                    "parsed": {
                        "type": "upgrade",
                        "info": {
                            "programDataAccount": "ProgData111111111111111111111111111111111",
                            "bufferAccount": "Buffer11111111111111111111111111111111111",
                        },
                    },
                    "accounts": [{"pubkey": "Program1111111111111111111111111111111111"}],
                }
            ],
        }
    )

    action = parsed.actions[0]
    assert action.metadata["known_program"]["name"] == "Upgradeable Loader"
    assert action.metadata["known_target"]["name"] == "Example Program Data"
    assert "known program upgrade loader: Upgradeable Loader" in action.metadata["role_hints"]
    assert action.metadata["related_addresses"][2]["label"] == "Example Program Data (program_data_account)"


def test_squads_set_authority_is_permission_change_not_upgrade() -> None:
    parsed = parse_squads_transaction(
        {
            "multisig": "SqMultisig",
            "proposalId": "p1",
            "instructions": [
                {
                    "programId": "SQDS4ep65T869z8u5wqf1xU8H2TAn3nq4pT7bOGovQS",
                    "parsed": {
                        "type": "setAuthority",
                        "info": {"newAuthority": "NewAuth111"},
                    },
                    "accounts": [{"pubkey": "Fallback111"}],
                }
            ],
        }
    )

    assert parsed.actions[0].kind is ActionKind.PERMISSION_CHANGE
    assert parsed.actions[0].target_address == "NewAuth111"


def test_squads_partial_decode_emits_structured_ambiguity() -> None:
    parsed = parse_squads_transaction(
        {
            "multisig": "SqMultisig",
            "proposalId": "p2",
            "instructions": [
                {"programId": None, "accounts": []},
                "skip-me",
            ],
        }
    )

    assert len(parsed.actions) == 1
    assert parsed.actions[0].kind is ActionKind.OTHER
    assert any(signal.code is AmbiguityCode.INSTRUCTION_PARTIAL_DECODE for signal in parsed.ambiguity_signals)
    assert any(signal.code is AmbiguityCode.INSTRUCTION_SKIPPED for signal in parsed.ambiguity_signals)


def test_squads_spl_approve_marks_approval_direction() -> None:
    parsed = parse_squads_transaction(
        {
            "multisig": "SqMultisig",
            "proposalId": "p3",
            "instructions": [
                {
                    "programId": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",
                    "parsed": {
                        "type": "approve",
                        "info": {
                            "mint": "Mint111",
                            "amount": "42",
                        },
                    },
                    "accounts": [{"pubkey": "Delegate111"}],
                }
            ],
        }
    )

    assert parsed.actions[0].kind is ActionKind.TRANSFER
    assert parsed.actions[0].asset_deltas[0].direction == "approval"
