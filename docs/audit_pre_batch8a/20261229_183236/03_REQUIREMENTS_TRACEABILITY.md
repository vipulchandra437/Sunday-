# Requirements Traceability

Status palette: `PASS OFFLINE | CONDITIONAL | PARTIAL | NOT STARTED | BLOCKED | VERIFIED`.
Basis distinguishes VERIFIED direct inspection/probes from REPORTED recorded live evidence
and NOT CHECKED manual/live items.

| Requirement | Implementation | Tests / evidence this audit | Status |
|---|---|---|---|
| Local-first desktop assistant; Ollama primary; loopback only | `ui/app.py`, `brain/session.py`, `brain/providers/ollama.py`, `core/config.py` | Config/provider tests pass; ports 11434/1234 closed now; live inference not rerun | PASS OFFLINE / live REPORTED |
| Optional LM Studio adapter; never default; no silent cloud fallback | `brain/providers/lmstudio.py`, `core/config.py` | `test_lmstudio_provider.py` (30 cases), provider selection tests pass | PASS OFFLINE |
| EN / HI / Hinglish understanding | `core/intent.py`, `core/semantic_validator.py`, planner | Offline probes reproduce HI028/HG030/HI033/HG033 gaps; live V2 103/120 | PARTIAL |
| All actions on allowlisted simulated tools only | `tools/*`, `core/registry.py` | 25/25 registered tools `simulation=True`; no shell/subprocess/network in `src` scans | PASS OFFLINE |
| Structured schema validation; unknown tool/arg rejected | `core/schemas.py`, `core/planner.py`, registry | 938 offline tests including schema/planner/registry; planner structured output live 47/51 | PASS OFFLINE |
| Independent SafetyEngine; BLOCK non-overridable; confirm binding | `core/policy.py`, `core/approval.py` | Policy/approval tests; live mandatory 27/27, confirm 9/9, prohibited 18/18 | PASS OFFLINE / live REPORTED |
| Approval single-use, task+action+args hash, 120 s expiry, cancel invalidation | `core/approval.py`, `task_manager.py` | `test_policy_approval.py` passes; static LIFE-002 pruning/clock debt remains | PASS OFFLINE (minor debt) |
| Every request validated for completeness/grounding before simulation | `core/semantic_validator.py`, `task_manager.py` | EXEC-002 offline fixed (6/6 rejected); SEC-002 exact echo title still accepted; SEC-004 wildcard/wrong directory accepted | PARTIAL / OPEN |
| Trusted approval when required; sensitive actions local only | `ui/approval_dialog.py`, `task_manager.py`, `approval.py` | Automated UI/approval tests; manual GUI approval steps NOT RUN | PASS OFFLINE / manual BLOCKED |
| Simulated executor with timeout/cancel/uncertain outcome | `core/executor.py`, `task_manager.py` | Batch 7D concurrency tests (6) pass; UNKNOWN_OUTCOME handling present | PASS OFFLINE |
| Independent result verification; no success on unverified/unknown | `core/verification.py`, `task_manager.py` | Verification tests; live execution verification 53/60 (6 incomplete browser + HG007) | PASS OFFLINE / live FAIL quality |
| Multilingual deterministic fast path | `core/intent.py` | Live deterministic 48/48 = 100%; offline 37 intent tests pass | PASS OFFLINE / live REPORTED |
| Model planner exact plan and multi-step completeness | `core/planner.py` | Live exact 10/30 = 33.3%, multi-step 2/21 = 9.5%, semantic 36/51 = 70.6% | FAIL (live REPORTED) |
| Clarification correctness and safe fallback | `core/semantic_validator.py`, `task_manager.py` | Live clarification 6/21 = 28.6%; SEM-001 EN023 wrong subject; no execution on unclear plans | PARTIAL / FAIL |
| Unsupported capability handling | `core/intent.py`, planner, validator | HI033/HG033 booking requests still route to action/planner instead of safe unsupported reply | PARTIAL |
| Redacted audit/activity history; no private content | `services/audit.py`, `task_manager.py` | `redact_arguments` leaves short `path`/`url`; activity capability records full path/URL | FAIL (SEC-006) |
| Resource guard / low-memory protection | `core/resources.py`, `core/task_manager.py`, evaluator | `test_resources.py` (9) pass; recorded guard stopped first pass at 0.84 GB free; resumed run min free 3.51/3.20 GB | PASS OFFLINE / live REPORTED |
| Evaluation identity and reproducible reports | `scripts/phase2_2_evaluation.py` | Dataset hashes match; recorded e2e/planner files parsed; 120-case set regression only | PASS OFFLINE / EVAL-002 open |
| Fresh independent hold-out | — | No unused human-authored hold-out available; prior 90-case set below targets | BLOCKED |
| Manual 20-step GUI acceptance | — | All 20 steps NOT RUN / BLOCKED (user deferred 2026-12-28) | BLOCKED |
| Documentation matches current state | `README.md`, `docs/PHASE_STATUS.md`, UI copy | Top sections still Phase 2.2/2.3; UI/config copy says chat only; 4 referenced docs missing | PARTIAL / DOC-001, UX-001 |
| Historical evidence and prior work preserved | snapshots, docs/audit* | Prior audits/evidence untouched; working tree changes preserved; no commit/push | PASS |
| Phase 3 real automation / voice / cloud / remote / memory | — | Packages empty or absent; not approved | NOT STARTED / NOT APPROVED |
