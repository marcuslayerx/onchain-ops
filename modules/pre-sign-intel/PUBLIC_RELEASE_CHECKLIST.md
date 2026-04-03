# Public v1 release checklist (pre-sign-intel)

Use this as the shortest operational path from RC to public v1.

## 1) Contract + examples lock (must pass)

- [x] Locked canonical markdown examples exist under `examples/locked/`
- [x] Stable JSON contract examples exist under `examples/locked/`
- [x] Output contract documented in `OUTPUT_CONTRACT.md`
- [ ] Snapshot assertions wired in CI for markdown + JSON fixtures

## 2) Onboarding polish (must pass)

- [x] `README.md` has 60-second quickstart
- [x] `QUICKSTART.md` covers first-run flow and bring-your-own payload
- [x] `DEMO.md` provides 5-minute operator script
- [x] Canonical artifact links are repo-browsable

## 3) Packaging/release metadata (must pass)

- [ ] Confirm public license text and include `LICENSE`
- [ ] Tag release version and changelog entry for public v1
- [ ] Verify `pyproject.toml` metadata for publication posture
- [ ] Dry-run install in clean environment and execute quickstart commands

## 4) Runtime quality gate (must pass)

- [ ] `pytest` passing on release commit
- [ ] Confidence and ambiguity behavior validated for all fixtures
- [ ] Blocked-confidence behavior documented in user-facing docs

## 5) Public launch notes (must pass)

- [x] `RELEASE_NOTES.md` summarizes RC stabilization
- [ ] Add final v1 section with migration/compat notes
- [ ] Include known limitations and roadmap pointer (`ROADMAP.md`)

---

## Definition of done for public v1

Ship when all unchecked items above are complete, especially:
1. CI snapshot locks,
2. explicit public license decision,
3. clean-environment install + quickstart validation.
