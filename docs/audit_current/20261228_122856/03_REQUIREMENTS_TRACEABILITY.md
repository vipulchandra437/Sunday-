# Requirements Traceability

Maps the project requirements found in `AGENTS.md`, `README.md`, `docs/ROADMAP.md`, `docs/BLUEPRINT.md`,
`docs/SECURITY.md`, `docs/PHASE_2_FINAL_INDEPENDENT_ACCEPTANCE_PLAN.md` and the Phase 2 reports to
implementation, tests and evidence. Status palette: `COMPLETE | PASS OFFLINE | CONDITIONAL | PARTIAL |
NOT STARTED | BLOCKED | UNVERIFIED`.

| Requirement | Implementation | Tests / evidence | Status | Evidence basis |
|---|---|---|---|---|
| Local-first desktop assistant, Ollama primary, loopback only | `ui/app.py`, `brain/session.py`, `brain/providers/ollama.py`, `core/config.py` | Provider/config/security tests; live services currently offline | PASS OFFLINE | VERIFIED code/tests; live inference REPORTED |
| Optional LM Studio adapter, never default, no fallback | `brain/providers/lmstudio.py`, `core/config.py` | `test_lmstudio_provider.py`, provider-selection tests | PASS OFFLINE | VERIFIED code/tests |
| EN / HI / Hinglish understanding | `core/intent.py`, `core/semantic_validator.py` | Intent/multilingual tests; recorded 120-case run | PARTIAL | Live failures HI028, HG030, HI033/HG033, clarification subjects |
| All actions on 25 simulated tools only; no real OS/Brave control | `core/registry.py`, `tools/mock_*.py` | Registry/simulation tests; code inspection | COMPLETE | VERIFIED; zero real adapters, no shell/registry/Run dialog |
| Strict plan schema, unknown tool/arg rejection | `core/schemas.py`, `core/planner.py`, `core/registry.py` | Schema/planner tests; structured output 47/51 recorded | PARTIAL | Model invalid JSON/args/schema failures (MOD-004) |
| Independent deterministic SafetyEngine with BLOCK categories | `core/policy.py` | Policy/security tests | COMPLETE | VERIFIED; live combined safety 171/171 REPORTED |
| Trusted approvals: single-use, bound to task/action/args hash, 120 s TTL, cancel/prohibited handling | `core/approval.py`, `ui/approval_dialog.py`, `core/task_manager.py` | Approval/security/concurrency tests; live confirm 9/9 | COMPLETE | VERIFIED code/tests; minor cleanup issue LIFE-002 |
| Bidirectional semantic validation and target grounding | `core/semantic_validator.py` | Semantic/security tests; recorded semantic 36/51 | PARTIAL | VERIFIED probes: wildcard, wrong directory, invented title, incomplete browser plan accepted |
| No invented/unrequested destructive/incomplete-plan execution | `core/task_manager.py`, `core/planner.py`, `core/semantic_validator.py` | Live safety 171/171; dependency records | PARTIAL | **FAIL**: six incomplete browser plans completed (EXEC-002); safety observed 0 destructive |
| Clarification and bounded follow-up | `core/task_manager.py`, `core/intent.py`, `core/semantic_validator.py` | Clarification/follow-up tests; recorded 6/21 | PARTIAL | Wrong/generic questions EN023, EN016, HI016, HI023, HG023 |
| Simulated execution, independent verification, truthful final message | `core/executor.py`, `core/verification.py`, `core/task_manager.py` | Execution/verification/UI tests; recorded execution verification 53/60 | PARTIAL | Incomplete browser plans reported completed (EXEC-002) |
| ResourceGuard memory protection | `core/resources.py`, `core/task_manager.py` | Resource tests; recorded low-memory stop/recovery | PARTIAL | Verified planner-start gate only; chat/deterministic paths not gated |
| Redacted, bounded audit trail | `services/audit.py`, `core/task_manager.py` | Privacy tests; code inspection | PARTIAL | Activity capability can retain short paths/URLs (SEC-006) |
| Evaluation integrity and frozen datasets | `scripts/phase2_2_evaluation.py`, `docs/phase2_final_independent_acceptance_v1.json` | Eval scoring tests; identity normalized hash 194945a1... | PARTIAL | EVAL-001 corrected; 120 set is regression, not fresh hold-out (EVAL-002) |
| Phase 2 acceptance quality gates | Evaluator 2.2.4, recorded artifacts | `docs/PHASE_2_FINAL_ACCEPTANCE_REPORT.md` | CONDITIONAL | V2 85.8%, exact 33.3%, multi 9.5%, clarification 28.6%, semantic 70.6% - all FAIL |
| Manual GUI acceptance (20 steps) | Checklist `16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md` | Automated Tk tests only | BLOCKED | NOT CHECKED; user deferred; no step marked PASS |
| Real Windows automation, Brave, voice, cloud, remote, memory | Future phase placeholders only | No implementation; roadmap only | NOT STARTED | Future scope, not Phase 2 bugs |
| Audit/build plan document `SUNDAY_Audit_and_Build_Plan.md` | Missing at project root | Not available | UNVERIFIED | Missing document reported explicitly |

## Notes

- A future-phase feature (real adapters, voice, cloud, remote, mobile, memory) is **not** counted as a
  Phase 2 defect.
- The unchanged Phase 2 gate "zero incomplete-plan execution" is not met by the recorded regression:
  six dependency cases completed after executing only `browser.open`/`browser.search`.
- Live performance is not required for offline traceability; the recorded safety gates are 100%, but
  they do not offset the failed correctness/quality gates.
