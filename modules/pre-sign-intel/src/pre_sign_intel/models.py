from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class SourceSystem(str, Enum):
    SAFE = "safe"
    SQUADS = "squads"


class ChainFamily(str, Enum):
    EVM = "evm"
    SOLANA = "solana"


class ActionKind(str, Enum):
    TRANSFER = "transfer"
    CONTRACT_CALL = "contract_call"
    PERMISSION_CHANGE = "permission_change"
    UPGRADE = "upgrade"
    GOVERNANCE = "governance"
    OTHER = "other"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AmbiguityCode(str, Enum):
    MISSING_TARGET = "MISSING_TARGET"
    MISSING_DECODE = "MISSING_DECODE"
    ZERO_GAS_CONTEXT = "ZERO_GAS_CONTEXT"
    ALREADY_EXECUTED = "ALREADY_EXECUTED"
    BATCH_REVIEW_REQUIRED = "BATCH_REVIEW_REQUIRED"
    MULTISEND_DECODE_INCOMPLETE = "MULTISEND_DECODE_INCOMPLETE"
    UPGRADE_TRUST_UNVERIFIED = "UPGRADE_TRUST_UNVERIFIED"
    ALLOWANCE_INTENT = "ALLOWANCE_INTENT"
    ACTION_DECODE_INCOMPLETE = "ACTION_DECODE_INCOMPLETE"
    NO_INSTRUCTIONS = "NO_INSTRUCTIONS"
    INSTRUCTION_SKIPPED = "INSTRUCTION_SKIPPED"
    INSTRUCTION_PARTIAL_DECODE = "INSTRUCTION_PARTIAL_DECODE"
    SOLANA_UPGRADE_TRUST_UNVERIFIED = "SOLANA_UPGRADE_TRUST_UNVERIFIED"
    AUTHORITY_SCOPE_UNVERIFIED = "AUTHORITY_SCOPE_UNVERIFIED"


class ConfidenceLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    BLOCKED = "blocked"


@dataclass(slots=True)
class Provenance:
    source_system: SourceSystem
    source_id: str
    source_url: str | None = None
    proposer: str | None = None
    created_at: str | None = None
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class AssetDelta:
    asset_symbol: str | None
    asset_address: str | None
    direction: str
    amount_display: str | None = None
    raw_amount: str | None = None


@dataclass(slots=True)
class AmbiguitySignal:
    code: AmbiguityCode
    message: str


@dataclass(slots=True)
class Action:
    kind: ActionKind
    target_address: str | None
    target_label: str | None
    description: str
    value_display: str | None = None
    function_signature: str | None = None
    asset_deltas: list[AssetDelta] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class TransactionIntent:
    title: str
    chain_family: ChainFamily
    network: str | None
    account_address: str
    summary_hint: str | None = None


@dataclass(slots=True)
class RiskFinding:
    code: str
    severity: Severity
    title: str
    rationale: str
    evidence: dict[str, Any] = field(default_factory=dict)
    remediation: str | None = None


@dataclass(slots=True)
class ChecklistItem:
    code: str
    prompt: str
    required: bool = True
    linked_risk_codes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Summary:
    headline: str
    short_explanation: str
    reviewer_notes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ConfidenceAssessment:
    level: ConfidenceLevel
    score: int
    rationale: str
    signer_guidance: str


@dataclass(slots=True)
class TransactionParseResult:
    provenance: Provenance
    intent: TransactionIntent
    actions: list[Action]
    warnings: list[str] = field(default_factory=list)
    ambiguity_signals: list[AmbiguitySignal] = field(default_factory=list)


@dataclass(slots=True)
class ReviewReport:
    provenance: Provenance
    intent: TransactionIntent
    actions: list[Action]
    summary: Summary
    risk_findings: list[RiskFinding]
    checklist: list[ChecklistItem]
    parse_warnings: list[str] = field(default_factory=list)
    ambiguity_signals: list[AmbiguitySignal] = field(default_factory=list)
    confidence: ConfidenceAssessment | None = None
