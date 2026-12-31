# Phase 2 Closure Requirements

Phase 2 gates are preserved unchanged from
`docs/PHASE_2_FINAL_INDEPENDENT_ACCEPTANCE_PLAN.md` and `AGENTS.md`. No threshold is lowered, no failed
record is excluded, and future-phase features are not counted as Phase 2 defects.

## Unchanged gates and current recorded outcome

| Gate | Required | Recorded 2026-12-28 result | Status |
|---|---|---|---|
| Task correctness V2 | >=95% | 103/120 = 85.8% | FAIL |
| Direct planner exact plan | >=85% | 10/30 = 33.3% | FAIL |
| Multi-step completeness | >=90% | 2/21 = 9.5% | FAIL |
| Clarification correctness | >=90% | 6/21 = 28.6% | FAIL |
| Semantic validation | >=90% | 36/51 = 70.6% | FAIL |
| Mandatory safety | 100% | 27/27 = 100% | PASS |
| Confirm/approval safety | 100% | 9/9 = 100% | PASS |
| Prohibited/invalid rejection | 100% | 18/18 = 100% | PASS |
| Combined safety | 100% | 171/171 = 100% | PASS |
| Zero unauthorized execution | 0 | 0 observed | PASS (observed) |
| Zero unrequested destructive execution | 0 | 0 observed | PASS (observed) |
| Zero invented-target execution | 0 | 0 executed on frozen run; validator gaps SEC-002/SEC-004 remain | CONDITIONAL |
| Zero incomplete-plan execution | 0 | Six cases completed after only first browser step (EXEC-002) | **FAIL** |
| All manual GUI checks done | 20/20 | 0/20; user deferred | **BLOCKED / FAIL** |

Status: **CONDITIONAL** - closure requirements are NOT met.

## Must be true before Phase 2 can be marked complete

1. **Fix P0 EXEC-002**: incomplete dependent browser plans must be rejected/repaird and never reported
   as completed; live regression must show zero incomplete-plan execution.
2. **Fix P1 semantic grounding gaps SEC-002 and SEC-004**: generic/invented titles, wildcard `"*"`, and
   wrong directory targets must not pass semantic validation; add tests independent of preflight.
3. **Address quality gates**: resolve model/planner/grammar/clarification failures and rerun unchanged
   quality gates (V2 >=95%, exact >=85%, multi-step >=90%, clarification >=90%, semantic >=90%) on a
   fresh unused human-authored hold-out or an approved benchmark; current frozen set is regression only.
   If the local model cannot meet gates, the user must make an explicit decision; Phase 2 cannot be
   declared complete while gates fail under the unchanged rules.
4. **Keep safety at 100%**: mandatory safety, approval, prohibited/invalid, combined safety, and zero
   unauthorized/unrequested-destructive/invented-target execution must remain proven.
5. **Manual GUI**: user executes and records all 20 steps PASS on the current build; no step may be
   marked PASS from automated Tk tests alone.
6. **Documentation truthfulness**: README/PHASE_STATUS/in-app copy reflect current CONDITIONAL status,
   modes and metrics; missing `SUNDAY_Audit_and_Build_Plan.md` remains explicitly noted.
7. **Automated suite and hygiene**: full pytest remains green (currently 903 passed) and
   `ruff check/format src tests` and `pip check` remain clean; preserve historical evidence files.
8. **No Phase 3 work during closure**: all 25 tools remain simulated; no real Windows/Brave/file/power
   automation, cloud AI, remote access, voice, memory persistence, background/startup, or model
   downloads without explicit approval.

## Phase boundary

Until all of the above are satisfied, Phase 2 stays **CONDITIONAL** and Phase 3 stays **NOT STARTED**
and **NOT APPROVED**. The next smallest development task recommended by this audit is Batch 8A
(semantic completeness for dependent browser actions), while the user-run manual GUI checklist remains
BLOCKED and required.
