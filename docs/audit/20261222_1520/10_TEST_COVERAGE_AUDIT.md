# Test Coverage Audit

## Existing suites (verified by file inspection and this session's runs)
| Suite | Files | Examples |
|---|---|---|
| Unit | `tests/unit/*` | schemas, registry, intent, planner, semantic, policy/approval, task manager, executor/verification, session, context, providers, UI, resources, datasets, corrections |
| Security | `tests/security/*` | Phase 1/2/2.1/2.2 boundary tests |
| Integration/E2E | - | no browser/cross-runtime E2E exists |

Last full run: **686 passed**, 0 failed, 0 skipped (project-local `.venv`); `pip check` clean;
`ruff check src tests` and `ruff format --check src tests` clean.

## Strengths
Approval binding/replay/expiry, cancellation, policy overrides, quoted/injected text, target
grounding, dataset integrity, provider protocol errors, UI interaction, ResourceGuard levels.

## Weaknesses and gaps
- No automated test for restrictions like "leave X closed" (SEC-001 escaped the suite).
- No automated test for filler-only titles in every route (SEC-002/003).
- No automated test for partial execution across steps (EXEC-001).
- No automated test that a chat reply cannot claim actions (CLAIM-001).
- No automated test for the terminal timeout state (LIFE-001).
- Manual GUI behavior (resize, approval dialog interaction, shutdown) is only partly automated.
- Intermittent Tk test behaviour led to the `--capture=no` workaround (TEST-001).
- No coverage percentage is reported in this audit: coverage tooling is not part of the project dependencies and was not installed. Python's stdlib `trace` could be used later, but it writes files, which this audit avoided.

## Recommendation
Every batch in `15_RECOMMENDED_DEVELOPMENT_PLAN.md` must add a regression test that fails on the current code before the fix.
