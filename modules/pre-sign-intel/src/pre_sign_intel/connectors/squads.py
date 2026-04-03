from __future__ import annotations

from typing import Any

from pre_sign_intel.address_labels import (
    build_label_trust_cues,
    describe_known_address,
    format_labeled_address,
)
from pre_sign_intel.models import (
    Action,
    ActionKind,
    AmbiguityCode,
    AmbiguitySignal,
    AssetDelta,
    ChainFamily,
    Provenance,
    SourceSystem,
    TransactionIntent,
    TransactionParseResult,
)


SYSTEM_PROGRAM = "11111111111111111111111111111111"
BPF_UPGRADEABLE_LOADER = "BPFLoaderUpgradeab1e11111111111111111111111"
TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
SQUADS_PROGRAM_HINT = "SQDS"
SQUADS_PERMISSION_TYPES = {
    "setAuthority",
    "setOwners",
    "setThreshold",
    "addMember",
    "removeMember",
}


def parse_squads_transaction(payload: dict[str, Any]) -> TransactionParseResult:
    multisig = _first_present(payload, ["multisig", "multisigPda", "vault"], "unknown-squads-multisig")
    proposal_id = _first_present(payload, ["proposalId", "transactionIndex", "id"], "unknown-squads-proposal")
    instructions = payload.get("instructions", []) or []
    actions = _extract_actions(instructions)
    ambiguity_signals = _squads_ambiguities(payload, actions)

    return TransactionParseResult(
        provenance=Provenance(
            source_system=SourceSystem.SQUADS,
            source_id=str(proposal_id),
            source_url=payload.get("url"),
            proposer=_string_or_none(payload.get("creator") or payload.get("proposer")),
            created_at=payload.get("createdAt"),
            raw=payload,
        ),
        intent=TransactionIntent(
            title=f"Squads proposal for {multisig}",
            chain_family=ChainFamily.SOLANA,
            network=_string_or_none(payload.get("cluster") or payload.get("network")),
            account_address=str(multisig),
            summary_hint=(
                f"Instruction decomposition extracted {len(actions)} action(s) from the Squads proposal."
                if actions
                else "Instruction-level analysis for the Squads payload is incomplete."
            ),
        ),
        actions=actions,
        warnings=[signal.message for signal in ambiguity_signals],
        ambiguity_signals=ambiguity_signals,
    )


def _extract_actions(instructions: list[Any]) -> list[Action]:
    actions: list[Action] = []
    for index, instruction in enumerate(instructions):
        if not isinstance(instruction, dict):
            continue
        program_id = _string_or_none(instruction.get("programId") or instruction.get("program"))
        parsed = instruction.get("parsed") if isinstance(instruction.get("parsed"), dict) else {}
        ix_type = _string_or_none(parsed.get("type") or instruction.get("name"))
        info = parsed.get("info") if isinstance(parsed.get("info"), dict) else {}
        accounts = instruction.get("accounts") if isinstance(instruction.get("accounts"), list) else []
        target = _infer_instruction_target(accounts, info)

        kind = _classify_instruction(program_id, ix_type)
        actions.append(
            Action(
                kind=kind,
                target_address=target,
                target_label=_infer_label(program_id, ix_type),
                description=_describe_instruction(program_id, ix_type, target),
                function_signature=ix_type,
                asset_deltas=_extract_asset_deltas(program_id, ix_type, info),
                metadata={
                    "program_id": program_id,
                    "instruction_index": index,
                    "account_count": len(accounts),
                    "is_fully_decoded": bool(program_id and ix_type),
                    "role_hints": _build_role_hints(program_id, ix_type, info),
                    "related_addresses": _extract_related_addresses(program_id, target, info),
                    "target_display": _target_display(program_id, target, ix_type),
                    "target_trust_hint": _instruction_trust_hint(program_id, ix_type, target),
                    "action_fingerprint": _instruction_fingerprint(kind.value, program_id, target, ix_type),
                    "known_target": describe_known_address(target),
                    "known_program": describe_known_address(program_id),
                },
            )
        )
    return actions


def _classify_instruction(program_id: str | None, ix_type: str | None) -> ActionKind:
    if program_id == BPF_UPGRADEABLE_LOADER or ix_type == "upgrade":
        return ActionKind.UPGRADE
    if ix_type in SQUADS_PERMISSION_TYPES:
        return ActionKind.PERMISSION_CHANGE
    if program_id and SQUADS_PROGRAM_HINT in program_id.upper():
        return ActionKind.PERMISSION_CHANGE
    if program_id == SYSTEM_PROGRAM and ix_type == "transfer":
        return ActionKind.TRANSFER
    if program_id == TOKEN_PROGRAM and ix_type in {"transfer", "transferChecked", "approve"}:
        return ActionKind.TRANSFER
    if ix_type in {"vote", "castVote", "executeTransaction"}:
        return ActionKind.GOVERNANCE
    return ActionKind.CONTRACT_CALL if program_id else ActionKind.OTHER


def _describe_instruction(program_id: str | None, ix_type: str | None, target: str | None) -> str:
    if ix_type:
        return f"Solana instruction {ix_type} against {target or program_id or 'unknown target'}"
    if program_id:
        return f"Solana program interaction with {program_id}"
    return "Squads proposal instruction pending decomposition"


def _extract_asset_deltas(
    program_id: str | None, ix_type: str | None, info: dict[str, Any]
) -> list[AssetDelta]:
    if program_id == SYSTEM_PROGRAM and ix_type == "transfer":
        lamports = _string_or_none(info.get("lamports"))
        return [
            AssetDelta(
                asset_symbol="SOL",
                asset_address=None,
                direction="out",
                raw_amount=lamports,
                amount_display=lamports,
            )
        ]

    if program_id == TOKEN_PROGRAM and ix_type in {"transfer", "transferChecked", "approve"}:
        token_amount = info.get("tokenAmount") if isinstance(info.get("tokenAmount"), dict) else {}
        amount = _string_or_none(
            info.get("amount")
            or token_amount.get("amount")
            or token_amount.get("uiAmountString")
        )
        mint = _string_or_none(info.get("mint"))
        direction = "approval" if ix_type == "approve" else "out"
        return [
            AssetDelta(
                asset_symbol=None,
                asset_address=mint,
                direction=direction,
                raw_amount=amount,
                amount_display=amount,
            )
        ]
    return []


def _infer_instruction_target(accounts: list[Any], info: dict[str, Any]) -> str | None:
    preferred = [
        info.get("destination"),
        info.get("to"),
        info.get("newAuthority"),
        info.get("mint"),
        info.get("programDataAccount"),
        info.get("programId"),
    ]
    for candidate in preferred:
        value = _string_or_none(candidate)
        if value:
            return value

    if not accounts:
        return None
    first = accounts[0]
    if isinstance(first, dict):
        return _string_or_none(first.get("pubkey") or first.get("address"))
    return _string_or_none(first)


def _infer_label(program_id: str | None, ix_type: str | None) -> str | None:
    if program_id == BPF_UPGRADEABLE_LOADER:
        return "upgradeable_loader"
    if program_id == TOKEN_PROGRAM:
        return "token_program"
    if program_id == SYSTEM_PROGRAM:
        return "system_program"
    if ix_type in SQUADS_PERMISSION_TYPES:
        return "authority_surface"
    if ix_type:
        return "program_instruction"
    return None


def _build_role_hints(program_id: str | None, ix_type: str | None, info: dict[str, Any]) -> list[str]:
    hints: list[str] = []
    if program_id == SYSTEM_PROGRAM and ix_type == "transfer":
        hints.append("native SOL movement")
    hints.extend(build_label_trust_cues(program_id))
    hints.extend(build_label_trust_cues(info.get("destination") or info.get("to") or info.get("newAuthority") or info.get("programDataAccount") or info.get("bufferAccount") or info.get("mint")))
    if program_id == TOKEN_PROGRAM and ix_type == "approve":
        hints.append("token delegate approval surface")
    if program_id == BPF_UPGRADEABLE_LOADER or ix_type == "upgrade":
        hints.append("upgradeable program control path")
    if ix_type in SQUADS_PERMISSION_TYPES:
        hints.append("multisig authority mutation")
    if info.get("newAuthority"):
        hints.append("new authority provided in decoded info")
    if info.get("destination") or info.get("to"):
        hints.append("explicit destination present")
    return hints


def _extract_related_addresses(program_id: str | None, target: str | None, info: dict[str, Any]) -> list[dict[str, str]]:
    related: list[dict[str, str]] = []
    if program_id:
        related.append(_related_address("program", program_id))
    if target:
        related.append(_related_address("target", target))
    if info.get("destination"):
        related.append(_related_address("destination", str(info["destination"])))
    if info.get("newAuthority"):
        related.append(_related_address("new_authority", str(info["newAuthority"])))
    if info.get("programDataAccount"):
        related.append(_related_address("program_data", str(info["programDataAccount"])))
    if info.get("bufferAccount"):
        related.append(_related_address("buffer", str(info["bufferAccount"])))
    if info.get("mint"):
        related.append(_related_address("mint", str(info["mint"])))
    return related


def _related_address(role: str, address: str) -> dict[str, str]:
    item = {"role": role, "address": address}
    known = describe_known_address(address)
    if not known:
        return item
    item["label"] = known["display_name"]
    item["source"] = known["source"]
    return item


def _target_display(program_id: str | None, target: str | None, ix_type: str | None) -> str | None:
    preferred = target or program_id
    if not preferred:
        return None
    known = format_labeled_address(preferred)
    if known and known != preferred:
        return known
    label = _infer_label(program_id, ix_type) or "address"
    return f"{label} · {preferred}"


def _instruction_trust_hint(program_id: str | None, ix_type: str | None, target: str | None) -> str:
    known_program = describe_known_address(program_id)
    known_target = describe_known_address(target)
    if program_id == BPF_UPGRADEABLE_LOADER or ix_type == "upgrade":
        base = "Verify release provenance, buffer account, and upgrade authority before trusting this instruction."
        if known_program and known_program.get("trust_note"):
            return f"{base} Local label note: {known_program['trust_note']}"
        return base
    if ix_type in SQUADS_PERMISSION_TYPES:
        return "Authority changes are trust-sensitive even when the program id is expected."
    if program_id == SYSTEM_PROGRAM and ix_type == "transfer":
        return "System transfer is straightforward structurally; trust still depends on destination and amount."
    if program_id == TOKEN_PROGRAM and ix_type == "approve":
        return "Token approve grants delegated control; confirm spender scope and revocation plan."
    if known_target and known_target.get("trust_note"):
        return f"Locally labeled target: {known_target['display_name']}. {known_target['trust_note']}"
    if known_program and known_program.get("trust_note"):
        return f"Locally labeled program: {known_program['display_name']}. {known_program['trust_note']}"
    return "Unknown instruction trust by default; confirm program ownership and decoded intent manually."


def _instruction_fingerprint(kind: str, program_id: str | None, target: str | None, ix_type: str | None) -> str:
    return "|".join([kind or "unknown_kind", program_id or "unknown_program", target or "unknown_target", ix_type or "unknown_ix"])


def _first_present(payload: dict[str, Any], keys: list[str], default: Any) -> Any:
    for key in keys:
        value = payload.get(key)
        if value not in (None, ""):
            return value
    return default


def _string_or_none(value: Any) -> str | None:
    if value in (None, ""):
        return None
    return str(value)


def _signal(code: AmbiguityCode, message: str) -> AmbiguitySignal:
    return AmbiguitySignal(code=code, message=message)


def _squads_ambiguities(payload: dict[str, Any], actions: list[Action]) -> list[AmbiguitySignal]:
    signals: list[AmbiguitySignal] = []
    instructions = payload.get("instructions") if isinstance(payload.get("instructions"), list) else []

    if not instructions:
        signals.append(
            _signal(
                AmbiguityCode.NO_INSTRUCTIONS,
                "Squads payload has no instruction list; do not approve without reconstructing the intended instruction bundle from source systems.",
            )
        )
    if payload.get("executedAt"):
        signals.append(
            _signal(
                AmbiguityCode.ALREADY_EXECUTED,
                "Payload appears already executed; treat this review as retrospective unless source state says otherwise.",
            )
        )
    if len(actions) > 1:
        signals.append(
            _signal(
                AmbiguityCode.BATCH_REVIEW_REQUIRED,
                "Squads proposal contains multiple instructions; signer confidence depends on verifying sequence and cross-instruction dependencies.",
            )
        )
    if any(action.kind is ActionKind.UPGRADE for action in actions):
        signals.append(
            _signal(
                AmbiguityCode.SOLANA_UPGRADE_TRUST_UNVERIFIED,
                "Upgradeable program action detected; verify program data account, authority, and release provenance before signing.",
            )
        )
    if any(action.kind is ActionKind.PERMISSION_CHANGE for action in actions):
        signals.append(
            _signal(
                AmbiguityCode.AUTHORITY_SCOPE_UNVERIFIED,
                "Authority mutation detected; verify threshold changes, signer scope, and emergency rollback assumptions.",
            )
        )

    ambiguous = [
        action
        for action in actions
        if action.kind in {ActionKind.OTHER, ActionKind.CONTRACT_CALL}
        and not action.metadata.get("is_fully_decoded")
    ]
    if ambiguous:
        signals.append(
            _signal(
                AmbiguityCode.INSTRUCTION_PARTIAL_DECODE,
                f"{len(ambiguous)} instruction(s) are only partially decoded (missing program or type); normalized intent is incomplete.",
            )
        )

    if len(actions) != len(instructions):
        signals.append(
            _signal(
                AmbiguityCode.INSTRUCTION_SKIPPED,
                "Some instruction entries were not parseable dict objects and were skipped during decomposition.",
            )
        )

    return signals
