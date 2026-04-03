# Demo script (5 minutes)

Use this flow to present `pre-sign-intel` as a signer-safety control plane.

## Demo promise in one sentence

"This takes a raw multisig proposal and produces a review artifact that shows intent, highlights risk, and clearly signals when review should pause."

## Framing to say out loud

- This tool is for **pre-sign review**, not blind auto-approval.
- The key behavior is not just decoding actions — it is making **uncertainty legible**.
- If confidence is low or blocked, the right outcome is often **"do not sign yet"**.

## 1) Safe multisend (high-signal demo)

```bash
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json
```

Call out:
- the quick verdict appears immediately,
- batched decomposition into 3 actions,
- clear upgrade/governance/transfer categorization,
- local role labels make the raw addresses legible without hiding the underlying address,
- high-severity privilege-change detection,
- explicit ambiguity codes and confidence score,
- signer guidance that keeps final trust decisions with humans.

## 2) Safe ambiguous payload (trust-model demo)

```bash
python -m pre_sign_intel safe tests/fixtures/safe_multisend_ambiguous.json
```

Call out:
- multisend wrapper detected but nested contents are not decoded,
- confidence drops to blocked,
- ambiguity code `MULTISEND_DECODE_INCOMPLETE` is explicit,
- the correct operator outcome is to stop and request deeper verification,
- this is exactly the behavior you want from a signer-safety tool.

## 3) Squads bundle (cross-chain parity)

```bash
python -m pre_sign_intel squads tests/fixtures/squads_upgrade_bundle.json
```

Call out:
- instruction-level decomposition,
- SOL transfer extraction,
- authority mutation and upgrade warnings,
- checklist linkage to risk findings,
- structured ambiguity around upgrade trust assumptions.

## 4) JSON handoff for automation

```bash
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json --format json
```

Call out:
- deterministic schema,
- machine-readable findings/checklist for workflow integrations,
- explicit `ambiguity_signals` and `confidence` objects for policy systems,
- forward-compatible fields for policy engines,
- `--output` can save artifacts directly instead of copy-pasting terminal output.

## 5) Fast-triage compact mode

```bash
python -m pre_sign_intel safe tests/fixtures/safe_multisend_upgrade.json --compact
```

Call out:
- quick operator-friendly review surface,
- reduced verbosity for incident channels,
- confidence and ambiguity still remain visible in compact output.

## Optional close

Finish with:

"The point is not that the tool always says yes. The point is that it surfaces hidden trust assumptions early enough for someone to say no."
