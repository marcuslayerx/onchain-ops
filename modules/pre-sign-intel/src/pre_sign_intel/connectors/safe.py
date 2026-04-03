from __future__ import annotations

from typing import Any

from pre_sign_intel.address_labels import (
    build_label_trust_cues,
    describe_known_address,
    format_labeled_address,
)


SAFE_MULTISEND = "0xA238CBeb142c10Ef7Ad8442C6D1f9E89e07e7761"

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


UPGRADE_METHODS = {"upgradeTo", "upgradeToAndCall"}
PERMISSION_METHODS = {
    "addOwnerWithThreshold",
    "removeOwner",
    "swapOwner",
    "changeThreshold",
    "setGuard",
    "setFallbackHandler",
    "enableModule",
    "disableModule",
}
GOVERNANCE_METHODS = {"castVote", "queue", "execute", "propose"}
TRANSFER_METHODS = {"transfer"}
ALLOWANCE_METHODS = {"approve", "increaseAllowance", "decreaseAllowance"}


def parse_safe_transaction(payload: dict[str, Any]) -> TransactionParseResult:
    safe_address = _first_present(payload, ["safe", "safeAddress", "wallet_address"], "unknown-safe")
    tx_id = _first_present(payload, ["id", "safeTxHash", "nonce"], "unknown-safe-tx")
    network = payload.get("chain") or payload.get("chainId")
    decoded = payload.get("dataDecoded") or {}

    actions = _extract_actions(payload)
    ambiguity_signals = _safe_ambiguities(payload, actions)

    summary_hint = None
    if decoded.get("method"):
        summary_hint = f"Primary Safe method: {decoded['method']}."
    elif payload.get("data"):
        summary_hint = "Raw calldata is present, but the supplied decode is incomplete or absent."

    return TransactionParseResult(
        provenance=Provenance(
            source_system=SourceSystem.SAFE,
            source_id=str(tx_id),
            source_url=payload.get("url"),
            proposer=_extract_safe_proposer(payload),
            created_at=payload.get("submissionDate") or payload.get("createdAt"),
            raw=payload,
        ),
        intent=TransactionIntent(
            title=f"Safe proposal for {safe_address}",
            chain_family=ChainFamily.EVM,
            network=str(network) if network is not None else None,
            account_address=str(safe_address),
            summary_hint=summary_hint,
        ),
        actions=actions,
        warnings=[signal.message for signal in ambiguity_signals],
        ambiguity_signals=ambiguity_signals,
    )


def _extract_actions(payload: dict[str, Any]) -> list[Action]:
    decoded = payload.get("dataDecoded") or {}
    method = _string_or_none(decoded.get("method"))
    target = _string_or_none(payload.get("to") or payload.get("target"))
    value = _string_or_none(payload.get("value"))

    if method == "multiSend":
        multisend_actions = _extract_multisend_actions(decoded, payload)
        if multisend_actions:
            return multisend_actions

    action_kind = _classify_safe_action(method, target, payload)
    description = _describe_safe_action(method, target, payload)
    asset_deltas = _extract_safe_asset_deltas(method, decoded, payload)

    return [
        Action(
            kind=action_kind,
            target_address=target,
            target_label=_infer_target_label(method, target),
            description=description,
            value_display=value,
            function_signature=method,
            asset_deltas=asset_deltas,
            metadata={
                "operation": payload.get("operation"),
                "method": method,
                "nonce": payload.get("nonce"),
                "has_data": bool(payload.get("data") or payload.get("dataDecoded")),
                "confirmations_submitted": len(payload.get("confirmations") or []),
                "role_hints": _build_safe_role_hints(method, target, decoded, payload),
                "related_addresses": _extract_safe_related_addresses(method, target, decoded, payload),
                "target_display": _target_display(target, method),
                "target_trust_hint": _safe_target_trust_hint(method, target, payload),
                "action_fingerprint": _safe_action_fingerprint(action_kind.value, target, method, value),
                "known_target": describe_known_address(target),
            },
        )
    ]


def _extract_multisend_actions(decoded: dict[str, Any], payload: dict[str, Any]) -> list[Action]:
    actions: list[Action] = []
    nested_entries = _extract_multisend_entries(decoded)

    for nested_index, entry in enumerate(nested_entries):
        nested_method = _string_or_none(entry.get("dataDecoded", {}).get("method"))
        nested_target = _string_or_none(entry.get("to"))
        nested_value = _string_or_none(entry.get("value"))
        nested_kind = _classify_safe_action(nested_method, nested_target, entry)

        actions.append(
            Action(
                kind=nested_kind,
                target_address=nested_target,
                target_label=_infer_target_label(nested_method, nested_target),
                description=_describe_nested_safe_action(entry),
                value_display=nested_value,
                function_signature=nested_method,
                asset_deltas=_extract_safe_asset_deltas(nested_method, entry.get("dataDecoded") or {}, entry),
                metadata={
                    "operation": entry.get("operation"),
                    "batch_index": nested_index,
                    "parent_method": decoded.get("method"),
                    "safe_nonce": payload.get("nonce"),
                    "role_hints": _build_safe_role_hints(nested_method, nested_target, entry.get("dataDecoded") or {}, entry),
                    "related_addresses": _extract_safe_related_addresses(nested_method, nested_target, entry.get("dataDecoded") or {}, entry),
                    "target_display": _target_display(nested_target, nested_method),
                    "target_trust_hint": _safe_target_trust_hint(nested_method, nested_target, payload),
                    "action_fingerprint": _safe_action_fingerprint(nested_kind.value, nested_target, nested_method, nested_value),
                    "known_target": describe_known_address(nested_target),
                },
            )
        )
    return actions


def _extract_multisend_entries(decoded: dict[str, Any]) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for item in decoded.get("parameters", []) or []:
        if not isinstance(item, dict) or item.get("name") != "transactions":
            continue
        nested = item.get("valueDecoded")
        if not isinstance(nested, list):
            continue
        for entry in nested:
            if isinstance(entry, dict):
                entries.append(entry)
    return entries


def _extract_safe_asset_deltas(
    method: str | None, decoded: dict[str, Any], payload: dict[str, Any]
) -> list[AssetDelta]:
    deltas: list[AssetDelta] = []
    params = _parameter_map(decoded)

    if method == "transfer":
        token_contract = _string_or_none(payload.get("to"))
        amount = _string_or_none(params.get("value") or params.get("amount"))
        deltas.append(
            AssetDelta(
                asset_symbol=None,
                asset_address=token_contract,
                direction="out",
                raw_amount=amount,
                amount_display=amount,
            )
        )
        return deltas

    if method in ALLOWANCE_METHODS:
        token_contract = _string_or_none(payload.get("to"))
        allowance = _string_or_none(
            params.get("value") or params.get("amount") or params.get("addedValue")
        )
        deltas.append(
            AssetDelta(
                asset_symbol=None,
                asset_address=token_contract,
                direction="approval",
                raw_amount=allowance,
                amount_display=allowance,
            )
        )
        return deltas

    if _has_nonzero_native_value(payload):
        amount = _string_or_none(payload.get("value"))
        deltas.append(
            AssetDelta(
                asset_symbol="ETH",
                asset_address=None,
                direction="out",
                raw_amount=amount,
                amount_display=amount,
            )
        )
    return deltas


def _describe_safe_action(method: str | None, target: str | None, payload: dict[str, Any]) -> str:
    if method in UPGRADE_METHODS:
        return f"Upgrade call targeting {target or 'unknown contract'}"
    if method in PERMISSION_METHODS:
        return f"Safe permission change via {method}"
    if method in GOVERNANCE_METHODS:
        return f"Governance action via {method}"
    if method == "transfer":
        return f"Token transfer routed to contract {target or 'unknown token'}"
    if method in ALLOWANCE_METHODS:
        return f"Token allowance change via {method} on {target or 'unknown token'}"
    if _has_nonzero_native_value(payload) and not payload.get("data"):
        return f"Native asset transfer to {target or 'unknown recipient'}"
    if method:
        return f"Contract call invoking {method} on {target or 'unknown target'}"
    return "Safe transaction call pending full calldata decode"


def _describe_nested_safe_action(entry: dict[str, Any]) -> str:
    nested_method = _string_or_none(entry.get("dataDecoded", {}).get("method"))
    target = _string_or_none(entry.get("to"))
    if nested_method:
        return f"Batched Safe subcall invoking {nested_method} on {target or 'unknown target'}"
    if _has_nonzero_native_value(entry):
        return f"Batched native asset transfer to {target or 'unknown recipient'}"
    return f"Batched Safe subcall to {target or 'unknown target'}"


def _classify_safe_action(
    method: str | None, target: str | None, payload: dict[str, Any]
) -> ActionKind:
    if method in UPGRADE_METHODS:
        return ActionKind.UPGRADE
    if method in PERMISSION_METHODS:
        return ActionKind.PERMISSION_CHANGE
    if method in GOVERNANCE_METHODS:
        return ActionKind.GOVERNANCE
    if method in TRANSFER_METHODS:
        return ActionKind.TRANSFER
    if method in ALLOWANCE_METHODS:
        return ActionKind.PERMISSION_CHANGE
    if (
        method is None
        and target is not None
        and _has_nonzero_native_value(payload)
        and not payload.get("data")
    ):
        return ActionKind.TRANSFER
    return ActionKind.CONTRACT_CALL


def _parameter_map(decoded: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for parameter in decoded.get("parameters", []) or []:
        if not isinstance(parameter, dict):
            continue
        name = parameter.get("name")
        if isinstance(name, str):
            result[name] = parameter.get("value")
    return result


def _extract_safe_proposer(payload: dict[str, Any]) -> str | None:
    proposer = payload.get("proposer")
    if isinstance(proposer, dict):
        return _string_or_none(proposer.get("value") or proposer.get("address"))
    return _string_or_none(proposer)


def _infer_target_label(method: str | None, target: str | None) -> str | None:
    if method in UPGRADE_METHODS:
        return "implementation_or_proxy"
    if method in PERMISSION_METHODS:
        return "safe_admin_surface"
    if method in GOVERNANCE_METHODS:
        return "governance_target"
    if method in TRANSFER_METHODS:
        return "token_contract"
    if method in ALLOWANCE_METHODS:
        return "token_allowance_surface"
    if target:
        return "target_contract"
    return None


def _build_safe_role_hints(
    method: str | None, target: str | None, decoded: dict[str, Any], payload: dict[str, Any]
) -> list[str]:
    params = _parameter_map(decoded)
    hints: list[str] = []

    if target == SAFE_MULTISEND:
        hints.append("known Safe multiSend dispatcher")
    hints.extend(build_label_trust_cues(target))
    if method in UPGRADE_METHODS:
        hints.append("upgrade path touching proxy/admin surface")
    if method in PERMISSION_METHODS:
        hints.append("Safe authority configuration surface")
    if method in GOVERNANCE_METHODS:
        hints.append("governance-controlled execution surface")
    if method in TRANSFER_METHODS:
        hints.append("token contract moving funds")
    if method in ALLOWANCE_METHODS:
        hints.append("allowance surface granting delegated spend")
    if payload.get("operation") == 1:
        hints.append("delegatecall-style Safe operation")
    if params.get("to"):
        hints.append("recipient present in decoded params")
    if params.get("newImplementation"):
        hints.append("new implementation address supplied")
    return hints


def _extract_safe_related_addresses(
    method: str | None, target: str | None, decoded: dict[str, Any], payload: dict[str, Any]
) -> list[dict[str, str]]:
    params = _parameter_map(decoded)
    related: list[dict[str, str]] = []

    if target:
        related.append(_related_address("target", target))
    if payload.get("safe"):
        related.append(_related_address("safe", str(payload["safe"])))
    proposer = _extract_safe_proposer(payload)
    if proposer:
        related.append(_related_address("proposer", proposer))
    if params.get("to"):
        related.append(_related_address("recipient", str(params["to"])))
    if params.get("newImplementation"):
        related.append(_related_address("new_implementation", str(params["newImplementation"])))
    return related


def _related_address(role: str, address: str) -> dict[str, str]:
    item = {"role": role, "address": address}
    known = describe_known_address(address)
    if not known:
        return item
    item["label"] = known["display_name"]
    item["source"] = known["source"]
    return item


def _target_display(target: str | None, method: str | None) -> str | None:
    if not target:
        return None
    known = format_labeled_address(target)
    if known and known != target:
        return known
    label = _infer_target_label(method, target)
    return f"{label or 'address'} · {target}"


def _safe_target_trust_hint(method: str | None, target: str | None, payload: dict[str, Any]) -> str:
    known = describe_known_address(target)
    if method in UPGRADE_METHODS:
        base = "High-trust path only if proxy/admin and new implementation provenance are independently verified."
        if known and known.get("trust_note"):
            return f"{base} Local label note: {known['trust_note']}"
        return base
    if method in PERMISSION_METHODS:
        return "Treat as control-plane sensitive even if the target address is familiar."
    if method in ALLOWANCE_METHODS:
        return "Allowance changes create ongoing spend authority; verify spender and exact amount."
    if method in TRANSFER_METHODS:
        return "Confirm recipient and amount against the off-chain request, not just the token contract."
    if target == SAFE_MULTISEND:
        return "Wrapper contract is expected for batched Safe execution, but nested calls still need human review."
    if known and known.get("trust_note"):
        return f"Locally labeled target: {known['display_name']}. {known['trust_note']}"
    if payload.get("trusted"):
        return "Payload carries a trusted annotation, but trust still depends on source provenance."
    return "Unknown target trust by default; verify address ownership and intended role before signing."


def _safe_action_fingerprint(kind: str, target: str | None, method: str | None, value: str | None) -> str:
    return "|".join([kind or "unknown_kind", target or "unknown_target", method or "unknown_method", value or "0"])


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


def _has_nonzero_native_value(payload: dict[str, Any]) -> bool:
    value = payload.get("value")
    if value in (None, 0, "0", "0x0"):
        return False
    text = str(value).strip().lower()
    return text not in {"", "0", "0x0"}


def _signal(code: AmbiguityCode, message: str) -> AmbiguitySignal:
    return AmbiguitySignal(code=code, message=message)


def _safe_ambiguities(payload: dict[str, Any], actions: list[Action]) -> list[AmbiguitySignal]:
    signals: list[AmbiguitySignal] = []
    decoded = payload.get("dataDecoded") if isinstance(payload.get("dataDecoded"), dict) else {}
    method = _string_or_none(decoded.get("method"))
    multisend_entries = _extract_multisend_entries(decoded)

    if not payload.get("to"):
        signals.append(_signal(AmbiguityCode.MISSING_TARGET, "Safe payload missing target address."))
    if not (payload.get("data") or payload.get("dataDecoded")):
        signals.append(
            _signal(
                AmbiguityCode.MISSING_DECODE,
                "Safe payload has no calldata decode; signer intent must be verified from raw payload context.",
            )
        )
    if payload.get("safeTxGas") in (None, "0", 0):
        signals.append(
            _signal(
                AmbiguityCode.ZERO_GAS_CONTEXT,
                "Safe payload does not include a meaningful gas estimate; execution readiness may differ from review assumptions.",
            )
        )
    if payload.get("isExecuted"):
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
                "Safe transaction expands into multiple sub-actions; review the full bundle and ordering, not just one decoded call.",
            )
        )
    if method == "multiSend" and not multisend_entries:
        signals.append(
            _signal(
                AmbiguityCode.MULTISEND_DECODE_INCOMPLETE,
                "Safe multiSend was detected but nested transactions were not decoded; do not infer signer intent from the top-level wrapper alone.",
            )
        )
    if any(action.kind is ActionKind.UPGRADE for action in actions) and not payload.get("trusted"):
        signals.append(
            _signal(
                AmbiguityCode.UPGRADE_TRUST_UNVERIFIED,
                "Upgrade-like action detected without a trusted implementation annotation; signer must verify implementation provenance manually.",
            )
        )
    if any(action.function_signature in ALLOWANCE_METHODS for action in actions):
        signals.append(
            _signal(
                AmbiguityCode.ALLOWANCE_INTENT,
                "Allowance mutation detected; treat it as delegated spend authority, not a one-time transfer.",
            )
        )
    if any(action.function_signature is None and action.metadata.get("has_data") for action in actions):
        signals.append(
            _signal(
                AmbiguityCode.ACTION_DECODE_INCOMPLETE,
                "At least one action has calldata but no decoded function; normalized intent is incomplete and needs raw calldata review.",
            )
        )

    return signals
