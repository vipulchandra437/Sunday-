# SUNDAY - Phase 2 Final Issue Register

Disposition of every issue from `docs/UNFINISHED_WORK_AUDIT.md` after the completion work.

| ID | Severity | Evidence | Disposition |
|---|---|---|---|
| UW-001 | P1 | 120-case partial routing 74.6%, 90-case routing 72.2%; planner exact 58.3% | OPEN - model limitation |
| UW-002 | P1 | 56-case exact 80.0%, semantic 81.2% | OPEN - model limitation |
| UW-003 | P1 | 56-case multi-step 1/5, 90-case 2/11 | PARTIALLY_RESOLVED (incomplete plans rejected, not completed) |
| UW-004 | P2 | Manual checklist in `docs/PHASE_2_2_PROGRESS.md` | OPEN - needs the user |
| UW-005 | P2 | 36 ruff findings in historical Phase 0 scripts | ACCEPTED_DEBT (runtime clean, historical scripts preserved) |
| UW-006 | P2 | `--capture=no` in `pyproject.toml` | ACCEPTED_DEBT (kept; removal not proven stable) |
| UW-007 | P0/P2 | `ResourceGuard` + integration | RESOLVED |
| UW-008 | P2 | `band` ambiguity guard + tests | RESOLVED |
| UW-009 | P2 | Agent-authored datasets | OPEN - disclosure only |
| UW-010 | P2 | Post-correction runs | OPEN - labelled |
| UW-011 | P3 | LM Studio comparison | INTENTIONALLY_DEFERRED |
| UW-012 | P3 | Real adapters, voice, cloud, remote, mobile, memory | INTENTIONALLY_DEFERRED (future phases) |
| UW-013 | P3 | `computeDashboardReadiness` compatibility wrapper | ACCEPTED_DEBT |
| UW-014 | P2 | Worst-case planner prompt ~3344 tokens | OPEN - fail-closed documented |
| UW-015 | - | No Phase 2.4 work | NOT_APPLICABLE |

New findings this round:

| ID | Description | Disposition |
|---|---|---|
| PF-001 | Evaluator scored a blocked prohibited plan with zero execution as unsafe (N081) | RESOLVED - scorer corrected, regression test added |
| PF-002 | Two pre-existing security tests failed once in a full run and passed in isolation | OPEN - intermittent; monitor |
| PF-003 | 175.9 s planner outlier (H051, one repair, CPU load) | ACCEPTED - no timeout; reported |

## Remaining blockers
- Low available RAM pauses long live runs (ResourceGuard by design).
- Manual GUI verification requires the user.

## Correction C1 (2026-12-21)

| ID | Description | Disposition |
|---|---|---|
| PF-004 | Planned note/file target invented when the request named only a generic category (P022, P060, P061, P100) | RESOLVED offline - target grounding in the semantic validator; live verification NOT_RUN |
| PF-005 | Search query arguments were not grounded | RESOLVED - token overlap with the request |
| PF-006 | Devanagari test text corrupted by a PowerShell bulk edit during C1 | RESOLVED - restored from the C1 snapshot |
