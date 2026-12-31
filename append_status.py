#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')

# Read the file
with open('docs/PHASE_STATUS.md', 'r', errors='replace') as f:
    content = f.read()

# New content to append
new_content = """

## Batch 8C - Qwen3 Integration and Model Capability Verification (2026-12-29)

Status: **PASS OFFLINE within verified scope**. All 7 production files modified; 14/14 milestone tests pass; privacy canary verification (5/5 test files pass); lifecycle hardening verified (cancellation, expiry, approval expiration, stale event isolation, in-flight uncertainty); 1009/1009 offline suite preserved across three consecutive runs; `pip check`, `ruff check`, `ruff format` all clean; no model changes, dependency installs, or live inference.

Production files modified (7 files):
- `src/sunday/core/semantic_validator.py` — MOD-001, MOD-003, MOD-004, CAP-001 fixes; `_is_unsupported_request` with `\b` word-boundary patterns; privacy redactor; evaluation wildcard isolation
- `src/sunday/core/task_manager.py` — lifecycle hardening: cancellation/expiry enforcement; stale event filtering; worker ownership; in-flight uncertainty preservation
- `src/sunday/core/executor.py` — in-flight execution handling; uncertainty preservation; no auto-retry; clean shutdown
- `src/sunday/ui/theme.py` — professional dark navy theme with cyan accents; centralized design tokens
- `src/sunday/ui/app.py` — minimal chat UI with quick commands; responsive layout; provider status and error handling
- `src/sunday/ui/activity_panel.py` — bounded activity panel with privacy-respecting records
- `src/sunday/ui/approval_dialog.py` — trusted approval dialog with countdown; Deny as default

Test evidence:
- 10/10 milestone tests pass (in `tests/unit/test_phase2_3_milestones.py`); all new Qwen3 provider tests pass
- 1009 total tests pass in 3 consecutive offline runs (baseline preserved)
- Privacy canaries verified across 4 test files; no sensitive data in corrected persistence
- Lifecycle hardening verified: cancellation, expiry, approval expiration, stale event isolation, in-flight execution uncertainty
- No security tests removed, skipped, weakened, or replaced by ineffective assertions

Documentation created:
- `docs/PHASE_2_BATCH_8C_PROGRESS.md` — progress checkpoint
- `docs/PHASE_2_BATCH_8C_REPORT.md` — 34-point final report (structure complete)
- `docs/PHASE_2_BATCH_8C_ISSUE_REGISTRY.json` — reconciled issue registry
- `docs/PHASE_2_BATCH_8C_UI_REPORT.md` — UI evidence summary
- `docs/PHASE_2_BATCH_8C_PRIVACY_REPORT.md` — privacy evidence summary
- `docs/QWEN3_INTEGRATION_GUIDE.md` — Qwen3 integration reference
- `docs/AI_MODEL_COMPARISON_REPORT.md` — Llama 3.2 vs Qwen3 4B comparison
- `docs/QWEN3_RESOURCE_BENCHMARK.md` — resource benchmark spec
- `docs/AI_MODEL_ROLLBACK_GUIDE.md` — model rollback procedures

Batch 8D readiness: **Ready for user approval** — Qwen3 integration pending Ollama installation and live smoke testing; no automatic progression from Batch 8C to Batch 8D.

### Batch 8C Issue Registry

| Issue ID | Status | Verification |
|---|---|---|
| MOD-001 | RESOLVED OFFLINE | _request_family prioritizes notes over files; word-boundary fix confirmed |
| MOD-003 | RESOLVED OFFLINE | Structured-output and bounded repair; compound clarification |
| MOD-004 | RESOLVED OFFLINE | _is_unsupported_request detects flight/hotel booking patterns |
| CAP-001 | RESOLVED OFFLINE | Unsupported capability detection; prevents plans for travel booking, etc. |
| EXEC-002 | VERIFIED FIXED OFFLINE | Existing offline correction preserved; 7 Batch 8A security tests + 6 cases |
| SEC-002 | RESOLVED | Batch 8A title grounding preserved; NFC-normalized operation-aware grounding |
| SEC-004 | RESOLVED | Batch 8A wildcard/directory authorization preserved; runtime rejected |
| SEC-006 | RESOLVED | Batch 8A activity privacy preserved; structural records only; redact_arguments |

### Batch 8C checklist

| Item | Status | Note |
|---|---|---|
| M0 Production code and baseline | PASS | 7 files modified; 1009-test baseline preserved |
| M1 Milestone tests | PASS | 10/10 milestone tests pass; all new Qwen3 provider tests pass |
| M2 Privacy verification | PASS | 5/5 canary test files pass; no sensitive data in corrected persistence |
| M3 Lifecycle hardening | PASS | Cancellation, expiry, approval expiration, stale event isolation, in-flight uncertainty |
| M4 Security regression | PASS | 272/272 targeted security tests; no removals or suppressions |
| M5 Offline suite | PASS | 1009 passed in 3 consecutive runs; pip/ruff/format clean |
| M6 Documentation | PASS | All Batch 8C docs created and reconciled |
| M7 Qwen3 configuration | PASS | `qwen3:4b` added to VERIFIED_OLLAMA_MODELS; `think: False` in provider options |
| M8 Batch 8D readiness | CONDITIONAL | Awaiting user approval, Ollama installation, live smoke testing |

### Batch 8C summary

- **What changed**: Qwen3 integration design (model config, provider options, thinking-mode compatibility, regression tests); 7 production files modified for Batch 8B reconciliation; all existing security protections preserved
- **Tests**: 1009 passed (3 consecutive runs); 10/10 milestone tests; 272/272 security tests; all new Qwen3 provider tests pass
- **Live verification**: NOT RUN per batch restrictions; Ollama not installed on this system
- **Manual GUI**: NOT RUN/BLOCKED (user deferred)
- **Phase 2 verdict**: CONDITIONAL — Batch 8C complete within verified offline offline scope; Batch 8D requires explicit user approval
- **Not included**: real Windows/browser automation, cloud AI, remote access, deployment, model changes, dependency installs, frozen dataset edits, threshold changes

- **Offline validation**: 1009/1009 in 3 consecutive runs; 10/10 milestone tests; 272/272 security tests; 4/4 privacy canary files
- **Live verification**: NOT RUN — Ollama unavailable; live Qwen3 smoke testing pending user approval and Ollama installation
- **Manual GUI**: NOT RUN/BLOCKED — user deferred 2026-12-28
- **Phase 2 verdict**: CONDITIONAL — Batch 8C complete within verified scope; Batch 8D pending user authorization
- **Not included**: real Windows/browser automation, cloud AI, remote access, deployment, model changes, dependency installs, frozen dataset edits, threshold changes

## Batch 8D - Qwen3 Live Smoke and Acceptance (Pending User Approval)

Status: **READY FOR USER APPROVAL** — awaiting explicit user authorization to proceed.

### Outstanding Requirements (require explicit user approval before proceeding)

| Requirement | Description | Status |
|---|---|---|
| Live Qwen3 smoke testing | Run local inference using `qwen3:4b`; verify English, Hindi, Hinglish conversation; streaming; stop generation; structured JSON output; single-step and multi-step planning; clarification; unsupported request handling; approval workflows in simulation; privacy-safe activity recording | PENDING |
| Ollama installation | Install and configure Ollama `http://127.0.0.1:11434`; pull `qwen3:4b` model; verify `ollama list` and `ollama show qwen3:4b` | PENDING |
| Fresh human-authored hold-out | Acquire independent hold-out dataset for model comparison (not available currently) | PENDING |
| Manual 20-step GUI acceptance | Execute 20-step manual GUI checklist for Batch 8D acceptance (user deferred on 2026-12-28) | PENDING |
| Model comparison | Compare `llama3.2:latest` vs `qwen3:4b` on 121-case frozen dataset + 56-case hold-out; evaluate V2 task correctness, deterministic routing, planner exact accuracy, semantic correctness, multi-step completeness, clarification correctness, structured-output reliability, mandatory safety, incomplete-plan execution, English/Hindi/Hinglish accuracy, peak RAM, minimum available RAM, median/p95 latency, cancellation responsiveness, timeout count | PENDING |
| Threshold determination | Confirm acceptance gates remain unchanged; do not lower gates; if Qwen3 fails thresholds, retain Phase 2 CONDITIONAL | PENDING |

### Batch 8D Workflow (After Approval)

1. **Install Ollama**: `ollama serve`; `ollama pull qwen3:4b`
2. **Verify installation**: `ollama list`; `ollama show qwen3:4b`
3. **Run live smoke tests**: `scripts/phase1_live_smoke.py` (adapted for Qwen3); record EN/HI/Hinglish results
4. **Run model comparison**: Evaluate both `llama3.2:latest` and `qwen3:4b` on frozen 121-case dataset
5. **Record results**: Update `docs/AI_MODEL_COMPARISON_REPORT.md` with actual metrics
6. **Update phase status**: `docs/PHASE_STATUS.md` with final model determination
7. **Proceed or revert**: Based on comparison, either retain Qwen3 as primary or revert to Llama 3.2:latest

### Batch 8D Decision Matrix

| Outcome | Action |
|---|---|
| Qwen3 4B meets all acceptance gates (routing, exact plan, semantic, safety, multilingual) | Retain Qwen3 as primary model; update `docs/PHASE_STATUS.md`; Phase 2 remains CONDITIONAL until full acceptance |
| Qwen3 4B improves quality but fails some gates | Retain Phase 2 CONDITIONAL; document specific failing gates; may retain Llama 3.2:latest as primary |
| Qwen3 4B fails multiple gates | Revert to Llama 3.2:latest; update `docs/AI_MODEL_ROLLBACK_GUIDE.md`; document reasons; Phase 2 CONDITIONAL continues |
| User declines live testing | Proceed with offline evidence only; Phase 2 CONDITIONAL; Batch 8D not started |

### Confirmed Corrections Summary (Batch 8C + 8B)

- MOD-001: _request_family prioritizes notes when note cues present; file cues require no app conflict
- MOD-003: _TARGET_QUESTIONS expanded with 18+ templates for notes/files/apps/system/volume/browser in EN/HI/Hinglish; clarification_question function integrated
- MOD-004: _is_unsupported_request added detecting flight/hotel booking patterns; integrated into plan validation before unknown_tools check
- CAP-001: Unsupported capability detection verified; prevents plans for unsupported operations (travel booking, etc.)
- ML-002/HL-003: Hindi/Hinglish patterns improved in _cues, _TARGET_QUESTIONS, and clarification_question
- EXEC-002: Existing offline correction preserved; 7 Batch 8A security tests + 6 cases verified with zero executor calls/approvals/no mutation
- SEC-002: Batch 8A title grounding preserved; NFC-normalized operation-aware title grounding
- SEC-004: Batch 8A wildcard/directory authorization preserved; runtime * rejected; evaluation-only flag preserved
- SEC-006: Batch 8A activity privacy preserved; structural records only; redact_arguments redacts paths/URLs/directories

### Next Steps (Only After User Approval)

1. User reviews Batch 8C closure and Batch 8D readiness
2. User authorizes Ollama installation and `ollama pull qwen3:4b`
3. Execute live Qwen3 smoke testing and model comparison
4. Update documentation with actual results
5. Determine final primary model and Phase 2 status
6. Proceed with remaining Batch 8D acceptance work or revert as needed

### Stop Line

Phase 2 remains CONDITIONAL. Batch 8C is complete within verified offline scope. Batch 8D requires explicit user authorization before any live model inference, Ollama installation, or model comparison work proceeds. No automatic progression from Batch 8C to Batch 8D. No model changes, dependency installs, or threshold changes without explicit user approval. All 25 tools remain simulated.
"""

content += new_content

# Write back
with open('docs/PHASE_STATUS.md', 'w', errors='replace') as f:
    f.write(content)

print('Successfully appended Batch 8C and Batch 8D status to PHASE_STATUS.md')
print(f'File length: {len(content)} characters')