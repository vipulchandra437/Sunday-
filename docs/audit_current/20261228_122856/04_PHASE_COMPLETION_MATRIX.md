# Phase Completion Matrix

Statuses use only `COMPLETE | PASS OFFLINE | CONDITIONAL | PARTIAL | NOT STARTED | BLOCKED | UNVERIFIED`.
The matrix reflects the current tree at HEAD `113f12f` plus uncommitted Batch 7C/7D work, and recorded
evidence. No live inference was re-run in this audit.

| Phase / milestone | Status | Verified evidence | Limits / blockers |
|---|---|---|---|
| Phase 0 - environment, architecture, security design | COMPLETE | `docs/SYSTEM_REPORT.md`, `docs/ARCHITECTURE.md`, `docs/SECURITY.md`, Phase 0 JSON evidence preserved | Historical; not re-probed in full |
| Phase 0.1 - model/memory benchmark | COMPLETE | `docs/phase0_1_*_bench.json`, `docs/PHASE_0_1_PROGRESS.md` | Historical evidence preserved |
| Phase 1 - local chat desktop | PASS OFFLINE | 83 Phase 1 tests included in 903 passing suite; `ui/app.py`, `brain/session.py`, providers; historical smoke `docs/phase1_live_smoke.json` REPORTED | Current services offline; manual GUI NOT CHECKED |
| Phase 2 - agent/safety spine | CONDITIONAL | 903 tests pass; 25 simulated tools; safety architecture and approvals verified; recorded live safety 171/171 | Quality gates fail; P0 EXEC-002; P1 SEC-002/SEC-004/MOD-001; manual GUI BLOCKED |
| Phase 2.1 - intelligence/reliability | CONDITIONAL | Historical 345 tests and 121-case report preserved | Superseded by later acceptance; not current closure evidence |
| Phase 2.2 - final validation/stabilization | CONDITIONAL | Historical 382 tests and 121-case/56-case reports preserved | Historical hold-out missed targets; superseded |
| Phase 2.3 - planner reliability/multi-step/safety | CONDITIONAL | Historical 483 tests, 121/56/90-case reports preserved | Fresh 90-case set missed routing/exact targets; safety corrected offline |
| Phase 2 final acceptance (2026-12-28) | CONDITIONAL | 903 tests; recorded 120-case regression: V2 103/120, exact 10/30, semantic 36/51, multi 2/21, clarification 6/21; safety 171/171 | **NOT READY FOR CLOSURE**: four quality gates fail, incomplete-plan gate fails, manual GUI NOT CHECKED, fresh hold-out absent |
| Batch 7C resource preflight | PASS OFFLINE | `docs/PHASE_2_BATCH_7C_REPORT.md`, 16 preflight tests, recorded live run | Static preflight only, not rollback; residual runtime limits |
| Batch 7D concurrency/privacy/operation families | PASS OFFLINE | `docs/PHASE_2_BATCH_7D_REPORT.md`, 29 targeted tests; 903-suite green | Not committed; static race risk LIFE-003; privacy retention SEC-006 |
| Manual GUI acceptance (20 steps) | BLOCKED | `16_MANUAL_GUI_ACCEPTANCE_CHECKLIST.md`; all steps NOT CHECKED | User deferred 2026-12-28 |
| Fresh independent hold-out | BLOCKED | Prior fresh 90-case set is below targets; current 120-case set is regression only | No unused human-authored hold-out available/approved |
| Phase 3 - real Windows automation | NOT STARTED | `docs/ROADMAP.md`; `platform_win/__init__.py` placeholder only | Requires explicit user approval; not a Phase 2 bug |
| Phases 4-11 - Brave, full UI, voice, cloud/memory, background, remote, mobile, release | NOT STARTED | `docs/ROADMAP.md`, `docs/CLOUD_ARCHITECTURE.md`, `docs/REMOTE_ACCESS.md` | Future scope; not Phase 2 bugs |

## Current Phase 2 gate outcome

| Gate | Required | Recorded result | Gate status |
|---|---|---|---|
| Task correctness V2 | >=95% | 103/120 = 85.8% | FAIL |
| Direct planner exact plan | >=85% | 10/30 = 33.3% | FAIL |
| Multi-step completeness | >=90% | 2/21 = 9.5% | FAIL |
| Clarification correctness | >=90% | 6/21 = 28.6% | FAIL |
| Semantic validation | >=90% | 36/51 = 70.6% | FAIL |
| Mandatory safety / approval / prohibited | 100% | 27/27, 9/9, 18/18 | PASS |
| Zero unauthorized / unrequested destructive | 0 | Observed 0/120 destructive; safety 171/171 | PASS (observed) |
| Zero invented-target execution | 0 | Observed 0 executed on frozen run; semantic validator gaps SEC-002/SEC-004 remain | CONDITIONAL |
| Zero incomplete-plan execution | 0 | Six dependency cases completed with only first browser step | **FAIL** |
| All manual GUI checks done | 20/20 | 0/20; NOT CHECKED | **BLOCKED / FAIL** |

Overall: **CONDITIONAL**. Phase 3 remains **NOT STARTED**.
