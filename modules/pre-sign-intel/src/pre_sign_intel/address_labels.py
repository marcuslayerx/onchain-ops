from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class KnownAddressLabel:
    address: str
    name: str
    role: str
    chain_family: str | None = None
    network: str | None = None
    source: str = "local_registry"
    trust_note: str | None = None
    is_system: bool = False

    @property
    def display_name(self) -> str:
        return f"{self.name} ({self.role})"


@lru_cache(maxsize=1)
def load_known_address_book() -> dict[str, KnownAddressLabel]:
    payload = _parse_simple_yaml(_default_registry_path().read_text())
    entries = payload.get("known_addresses")
    book: dict[str, KnownAddressLabel] = {}

    if not isinstance(entries, list):
        return book

    for entry in entries:
        if not isinstance(entry, dict):
            continue
        raw_address = entry.get("address")
        raw_name = entry.get("name")
        raw_role = entry.get("role")
        if not isinstance(raw_address, str) or not isinstance(raw_name, str) or not isinstance(raw_role, str):
            continue
        book[_normalize_address(raw_address)] = KnownAddressLabel(
            address=raw_address,
            name=raw_name,
            role=raw_role,
            chain_family=_string_or_none(entry.get("chain_family")),
            network=_string_or_none(entry.get("network")),
            source=_string_or_none(entry.get("source")) or "local_registry",
            trust_note=_string_or_none(entry.get("trust_note")),
            is_system=bool(entry.get("is_system", False)),
        )
    return book


def lookup_known_address(address: str | None) -> KnownAddressLabel | None:
    if not address:
        return None
    return load_known_address_book().get(_normalize_address(address))


def format_labeled_address(address: str | None) -> str | None:
    if not address:
        return None
    label = lookup_known_address(address)
    if not label:
        return address
    return f"{label.display_name} · {address}"


def build_label_trust_cues(address: str | None) -> list[str]:
    label = lookup_known_address(address)
    if not label:
        return []

    cues = [f"known {label.role.replace('_', ' ')}: {label.name}"]
    if label.is_system:
        cues.append("well-known system surface in bundled local registry")
    if label.trust_note:
        cues.append(label.trust_note)
    return cues


def describe_known_address(address: str | None) -> dict[str, str] | None:
    label = lookup_known_address(address)
    if not label:
        return None
    result = {
        "address": label.address,
        "name": label.name,
        "role": label.role,
        "display_name": label.display_name,
        "source": label.source,
    }
    if label.trust_note:
        result["trust_note"] = label.trust_note
    if label.chain_family:
        result["chain_family"] = label.chain_family
    if label.network:
        result["network"] = label.network
    return result


def _default_registry_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "known_roles.yaml"


def _normalize_address(value: str) -> str:
    return value.strip().lower()


def _string_or_none(value: Any) -> str | None:
    if value in (None, ""):
        return None
    return str(value)


def _parse_simple_yaml(text: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    current_list_name: str | None = None
    current_item: dict[str, Any] | None = None

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].rstrip()
        if not line.strip():
            continue

        stripped = line.lstrip()
        indent = len(line) - len(stripped)

        if indent == 0 and stripped.endswith(":"):
            current_list_name = stripped[:-1].strip()
            result[current_list_name] = []
            current_item = None
            continue

        if current_list_name is None:
            continue

        if stripped.startswith("- "):
            item: dict[str, Any] = {}
            remainder = stripped[2:].strip()
            if remainder:
                key, value = _split_key_value(remainder)
                item[key] = _parse_scalar(value)
            result[current_list_name].append(item)
            current_item = item
            continue

        if current_item is not None and ":" in stripped:
            key, value = _split_key_value(stripped)
            current_item[key] = _parse_scalar(value)

    return result


def _split_key_value(text: str) -> tuple[str, str]:
    key, value = text.split(":", 1)
    return key.strip(), value.strip()


def _parse_scalar(value: str) -> Any:
    if value == "":
        return ""
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    return value
