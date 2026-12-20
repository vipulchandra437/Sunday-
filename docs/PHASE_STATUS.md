# SUNDAY Phase Status

Current phase: **Phase 0 - Foundation and preparation**
Phase 0 status: **COMPLETE** (2026-12-20) - awaiting user approval for Phase 1.
Phase 1 status: **NOT STARTED** (do not begin without explicit approval).

## Phase 0 checklist

| Item | Status | Note |
|------|--------|------|
| Inspect existing project directory | PASS | Empty directory; no files overwritten |
| Read AGENTS.md / blueprint | PASS | Neither existed; blueprint reconstructed in `docs/BLUEPRINT.md`, reported missing |
| System audit (read-only) | PASS | `docs/SYSTEM_REPORT.md` |
| LM Studio connectivity and model verification | PASS | Server on 127.0.0.1:1234; LLM loaded |
| Model capability evaluation | PASS | 13 PASS / 2 FAIL items across probes; see `docs/SYSTEM_REPORT.md` section 4 |
| Technology stack review | PASS | `docs/DECISIONS.md` section 3 |
| Architecture design | PASS | `docs/ARCHITECTURE.md` |
| Security design | PASS | `docs/SECURITY.md` |
| Foundation files and skeleton | PASS | Listed below |
| Acceptance tests defined | PASS | `docs/TEST_MATRIX.md` |
| Limitations and blockers reported | PASS | See below |

## Files created in Phase 0

Root: `.gitignore`, `.env.example`, `pyproject.toml`, `README.md`, `AGENTS.md`.
Docs: `docs/BLUEPRINT.md`, `docs/ARCHITECTURE.md`, `docs/SECURITY.md`,
`docs/SYSTEM_REPORT.md`, `docs/DECISIONS.md`, `docs/TEST_MATRIX.md`,
`docs/PHASE_STATUS.md`, plus raw probe data `docs/phase0_lm_probe_results.json`,
`docs/phase0_behaviour_probe.json`.
Source skeleton: `src/sunday/__init__.py` and `__init__.py` markers in `core`,
`brain`, `tools`, `platform_win`, `voice`, `memory`, `ui`, `services`, and
`assets/.gitkeep`. No functional modules yet.
Tests skeleton: `tests/{unit,integration,security,e2e}/.gitkeep`.
Scripts: `scripts/phase0_lm_probe.py`, `scripts/phase0_behaviour_probe.py`
(stdlib only, read-only against LM Studio, simulate tools, execute nothing from
model output).

## Test summary (Phase 0)

- 38 Phase 0 checks defined in `docs/TEST_MATRIX.md`: 33 PASS, 2 FAIL, 3 NOT RUN.
- FAIL P0-22: LM Studio rejects `response_format.type=json_object` (HTTP 400).
  Resolved by design: use strict `json_schema` only.
- FAIL P0-28: model semantic accuracy on action classification 6/8 (recipe ->
  web_search; multi-intent dropped second step). Mitigations planned: step-list
  schema, deterministic fast paths, Pydantic validation, confirmation gates.
- NOT RUN P0-36/P0-37: venv creation and dependency installation await approval.
- NOT RUN P0-38: runtime compatibility checks for future-phase packages
  (CustomTkinter, Playwright+Brave, PyWinAuto, pystray, Ruff, PyInstaller) -
  reviewed on paper only, deferred to the phase that installs each package.

## Blockers and limitations

1. **Missing original blueprint** - reconstructed from the brief; replace if an original exists.
2. **Performance on this laptop** - ~4.7 tok/s streaming under load; 9-13 s per
   structured classification call. Must be mitigated in design (fast paths,
   short prompts/outputs, streaming, single in-flight call).
3. **RAM headroom** - only ~1.6-1.9 GB free while LM Studio model is loaded and
   Brave is open.
4. **No Hindi SAPI voice** installed; Hindi TTS blocked pending decision U-002.
5. **No "Hey Sunday" wake-word model** bundled with OpenWakeWord; custom model
   or temporary alternative needed (U-005).
6. **Model alignment** - abliterated model; safety fully external by design.
7. **Pending approvals** - venv + Phase 1 packages; Whisper model download later.

## Next steps (only after user approval)

1. User answers U-001..U-012 (at least U-003, U-004, U-006 needed for Phase 1).
2. Create `.venv` with `py -3.12 -m venv .venv`; install approved packages.
3. Phase 1: core pipeline (router, intent fast-path, planner with step-list
   schema, validator, safety engine, registry, executor, verification for
   system-info tool, activity log, cancellation, CLI harness) plus unit and
   security tests from `docs/TEST_MATRIX.md`.
4. Re-measure latency and the GPU-offload experiment; update DECISIONS.

## Stop line

No Phase 1 work has started. SUNDAY has no runnable application yet: Phase 0
delivered the audit, validated model, architecture, security design, docs and
project skeleton only.
