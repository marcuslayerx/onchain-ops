# pre-sign-intel output contract (stable v1 surface)

This document defines the public, stable output semantics for `pre-sign-intel` reports.

Scope:
- markdown output (`--format markdown`) for human review,
- JSON output (`--format json`) for tooling and policy systems.

Canonical examples live in `examples/locked/`.

---

## Stability guarantee

For the v1 line, consumers can rely on:

1. Top-level `ReviewReport` keys and nesting:
   - `provenance`, `intent`, `actions`, `summary`, `risk_findings`, `checklist`, `parse_warnings`, `ambiguity_signals`, `confidence`
2. Enum value strings being stable identifiers (unless a major-version change is announced).
3. `confidence.level` and `ambiguity_signals` remaining the primary escalation semantics.
4. Action-level `metadata.action_fingerprint` being stable for equivalent normalized actions.

Allowed non-breaking changes:
- adding optional fields,
- expanding hint text,
- adding new risk/checklist codes without removing existing ones.

Breaking changes (major version required):
- removing/renaming top-level fields,
- changing enum string values,
- changing fingerprint composition semantics.

---

## ReviewReport schema shape (JSON)

```json
{
  "provenance": { "source_system": "safe|squads", "source_id": "..." },
  "intent": { "chain_family": "evm|solana", "account_address": "..." },
  "actions": [
    {
      "kind": "transfer|upgrade|permission_change|governance|contract_call|other",
      "target_address": "...",
      "target_label": "...",
      "description": "...",
      "function_signature": "...",
      "asset_deltas": [],
      "metadata": {
        "target_display": "...",
        "role_hints": [],
        "target_trust_hint": "...",
        "action_fingerprint": "..."
      }
    }
  ],
  "summary": { "headline": "...", "short_explanation": "..." },
  "risk_findings": [{ "code": "...", "severity": "low|medium|high|critical" }],
  "checklist": [{ "code": "...", "prompt": "...", "required": true }],
  "parse_warnings": [],
  "ambiguity_signals": [{ "code": "...", "message": "..." }],
  "confidence": { "level": "high|medium|low|blocked", "score": 0, "rationale": "...", "signer_guidance": "..." }
}
```

---

## Confidence semantics (what signers can rely on)

- `high`: structured report is strong enough for normal signer workflow, with standard manual checks still required.
- `medium`: report is useful, but unresolved ambiguity/trust assumptions still require explicit human verification.
- `low`: treat as triage-only until ambiguity is resolved.
- `blocked`: **do not approve from this report alone**. Escalate for deeper decode/trust verification.

`confidence.score` is an ordinal aid for ranking and trend monitoring; policy should primarily key on `confidence.level` and specific ambiguity/risk codes.

---

## Trust cues (action metadata)

Stable trust-cue anchors for each action:

- `metadata.target_display`: signer-facing named target (raw address/program still present)
- `metadata.role_hints`: compact reasons this action deserves scrutiny
- `metadata.target_trust_hint`: short reviewer instruction for what to validate next
- local label provenance in markdown (and label source structures when present in metadata)

Important: labels are context, not proof. They must not be interpreted as allowlist decisions.

---

## Fingerprint semantics

`metadata.action_fingerprint` is the stable per-action diff key.

Consumer guidance:
- use for reviewer diffs, approval traceability, and alert de-duplication,
- do not treat as a cryptographic proof,
- compare alongside `source_system`, `source_id`, and ambiguity/risk context.

If fingerprint construction changes, that is a breaking contract change.

---

## Escalation semantics

Escalate review when any of the following are true:

1. `confidence.level == "blocked"`
2. critical ambiguity code present (e.g., decode incomplete for batched payloads)
3. sensitive risk findings (`SENSITIVE_PRIVILEGE_CHANGE`) without corresponding human verification

Operationally, downstream systems should map this to:
- secondary reviewer requirement,
- manual payload/source-system verification,
- explicit sign-off notes before execution.

---

## Canonical examples

- Markdown snapshots:
  - `examples/locked/safe-multisend-upgrade.review.md`
  - `examples/locked/squads-upgrade-bundle.review.md`
- JSON contract examples:
  - `examples/locked/safe-review.contract.json`
  - `examples/locked/squads-review.contract.json`

For blocked-confidence/partial-decode semantics, use fixture-backed tests plus ambiguity/confidence rules in this document.
