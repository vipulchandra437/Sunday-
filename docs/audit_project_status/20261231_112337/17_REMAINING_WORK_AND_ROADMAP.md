# 17_REMAINING_WORK_AND_ROADMAP

## Immediate work (Phase 2 acceptance)

| Priority | Item | Status |
|---|---|---|
| P0 | Manual GUI 20-step checklist (owner) | NOT RUN (BLOCKED) |
| P0 | Independent author/reviewer assignment (fresh, isolated) | BLOCKED |
| P1 | Owner decision: legacy routing route-source conflict vs V2-primary contract | OPEN (docs/PHASE_2_FINAL_ISSUE_REGISTRY.json CLOSURE-METRIC-001) |
| P1 | One official full live `--mode full` rerun under final source (if needed) | NOT run in this audit session (LM Studio unreachable) |
| P2 | Model/grammar gaps: HI028, HI033/HG033, HG030, HG040 | OPEN (model limitations; safety held) |

## Phase 3+ (future)

| Item | Scope | Dependency |
|---|---|---|
| Real Windows adapters | OS automation | manual GUI PASS, independent acceptance PASS, threat model, allowlist, concurrency proof |
| Brave browser automation | Real browser | adapter design + security review |
| Voice | input/output | Phase 6 |
| Persistent memory | storage | Phase 7 |
| Remote access / cloud | networking | Phase 9 / cloud phase; disabled by default |

## Critical path

Manual GUI PASS -> Independent acceptance PASS -> route-metric decision -> concurrency proof -> real adapter design review.
