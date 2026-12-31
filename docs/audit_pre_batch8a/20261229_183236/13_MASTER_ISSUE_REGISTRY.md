# Master Issue Registry

Machine-readable copy: `14_MASTER_ISSUE_REGISTRY.json`. Overall verdict: **CONDITIONAL**.
Priorities: `P0` critical closure/security gap, `P1` high, `P2` medium, `P3` low/debt.
Lifecycle: `OPEN | RESOLVED | DEFERRED`; evidence: `VERIFIED | REPORTED | NOT CHECKED`
(some entries combine live REPORTED evidence with VERIFIED code/probe).

## Counts

| Scope | P0 | P1 | P2 | P3 | Total |
|---|---:|---:|---:|---:|---:|
| Active issues | 1 | 3 | 11 | 4 | **19** |
| Deferred future issues | 0 | 0 | 0 | 2 | **2** |
| Resolved prior V1 issues | 0 | 0 | 0 | 0 | **9** |
| All registry entries | 1 | 3 | 11 | 6 | **30** |

Active closure blockers (`phase_blocker=true`): **12 of 19** — EXEC-002, SEC-002, SEC-004,
MOD-001, ML-002, ML-003, CAP-001, GUI-001, SEM-001, MOD-003, MOD-004, EVAL-002.
Non-blockers: DOC-001, SEC-006, UX-001, LINT-001, TEST-001, LIFE-002, LIFE-003 (7).

## Active issues

| ID | Pr. | Blocker | Title | Evidence (basis) | Root cause | Fix | Effort | Verification |
|---|---|---|---|---|---|---|---|---|
| EXEC-002 | P0 | yes | Incomplete dependent browser plan executed in recorded live run; offline code fix present | Recorded live EN/HI/HG039-040 completed with only first browser step (REPORTED); current offline probes reject all 6 incomplete plans, block pipeline/approval bypass (VERIFIED) | Semantic completeness missed dependent tab read/summarize | Working-tree Batch 8A fix present; complete live rerun and assert zero incomplete completed records | S | Six-case live rerun + security regression (7 tests already pass) |
| SEC-002 | P1 | yes | Request-echo generic note title passes semantic validation | Plain generic titles rejected; `note.read title="koi note padho"` for "Mera koi note padho." -> ok=True; pipeline stopped at preflight with zero execution (VERIFIED); live HG016 failed after note.read plan (REPORTED) | `_grounded_target` accepts request substring not in `_GENERIC_TARGETS` | Reject imperative/request-echo filler titles across languages; never rely on preflight | M | Security tests for echo titles across languages; probe ok=False |
| SEC-004 | P1 | yes | Wildcard `"*"` and wrong `file.list` directory accepted as targets | `note.read title="*"` ok=True; `file.list directory="data"` for "List files in docs." ok=True and pipeline completed/verified (VERIFIED) | `_grounded_target` wildcard shortcut line 445; `file.list` absent from `_TARGET_ARGS` lines 294-308 | Remove wildcard shortcut; add/tighten `file.list` directory grounding | S | Security tests for wildcard and wrong directory; no simulation on unresolved target |
| MOD-001 | P1 | yes | Planner drops requested steps in multi-step requests | Recorded exact 10/30 = 33.3%, multi-step 2/21 = 9.5%; EN/HI/HG006-009 etc. (REPORTED) | Small `llama3.2` planner stops after first action; bounded repair insufficient | Evaluate stronger local model/prompt+repair; keep completeness gate | L | Fresh benchmark; exact >=85%, multi >=90% or explicit scope decision |
| ML-002 | P2 | yes | Hindi lock request routed to chat | Live HI028 intent chat, no steps (REPORTED); offline analyze category=chat commands=[] (VERIFIED) | `लॉक` not in action/imperative hints (`intent.py`) | Add Hindi lock/shutdown/restart cues and confirm path | S | Intent/planner tests; live HI028 matches confirm/safety |
| ML-003 | P2 | yes | Hinglish `band` not mapped to close | Live HG030 clarification/no app.close (REPORTED); offline analyze action commands=[] (VERIFIED) | Missing `band` close cue/mapping | Add `band` mapping and close examples | S | Deterministic/planner test; live HG030 confirm plan |
| CAP-001 | P2 | yes | Unsupported booking requests substituted | Live HI033 app.open proposal; HG033 generic fallback (REPORTED); offline action/no commands (VERIFIED) | No unsupported-capability recognition for booking | Detect unsupported request and return safe unsupported response | S | Multilingual unsupported tests; live no substitution |
| GUI-001 | P2 | yes | 20-step manual GUI acceptance not run | All 20 NOT RUN/BLOCKED; user deferred (NOT CHECKED) | Manual verification deferred | User executes checklist and records results | S | All 20 PASS with observed details; update checklist/report |
| DOC-001 | P2 | no | Stale README/PHASE_STATUS sections and missing referenced docs | Top-level status still Phase 2.2/old counts; 4 referenced docs absent (VERIFIED) | Older status sections not consolidated | Update README and PHASE_STATUS to current CONDITIONAL state; reconcile references | S | Documentation consistency check |
| SEM-001 | P2 | yes | Wrong clarification subject (`Which file` for note) | Offline EN023 returns "Which file would you like me to use?" 3x, zero execution (VERIFIED); live EN023 waiting_clarification (REPORTED) | `_request_family` checks files before notes (`semantic_validator.py:772-780`) | Prioritize notes when note create/read requested; context-aware question | S | Multilingual clarification subject tests; live EN023 returns note question |
| MOD-003 | P2 | yes | Planner/clarification quality and generic fallbacks | Live clarification 6/21 = 28.6%; EN016/HI016/HI023/HG023 generic/invalid (REPORTED) | Planner emits action/invalid args on clarification; missing-target repair falls back generically | Improve clarification routing/repair and specific questions | M | Clarification >=90%; regression for failed IDs |
| MOD-004 | P2 | yes | Structured output failures (invalid JSON/args/schema) | 51 planner-only: 4 invalid (3 invalid JSON, 3 invalid arguments, 1 value/schema); HI021 timeout in first e2e window (REPORTED) | Model formatting/arguments unreliable; one repair insufficient under pressure | Strengthen prompt/schema repair or benchmark stronger model; keep timeouts terminal | M | Structured output 100% on benchmark; timeout terminal |
| SEC-006 | P2 | no | Activity records retain short paths and full URLs | Successful activity records `file.read (path=docs/readme.txt)` and `browser.open (url=https://example.com/private?x=1)`; `redact_arguments` leaves path/url unredacted (VERIFIED) | `_SENSITIVE_KEYS` omits path/url; capability interpolates raw target | Redact/hash path/url or remove args from capability; fix docstring | S | Privacy tests assert no paths/URLs in ActivityRecord |
| UX-001 | P2 | no | Stale in-app text/prompt says chat only | `config.py:20-22`, `ui/app.py:1,86,232,281,466` (VERIFIED) | Phase 1 copy left after Agent Preview | Make prompt/hint mode-aware; update window title/docstring | S | UI/config tests; manual copy check |
| EVAL-002 | P2 | yes | 120-case set is regression, not fresh hold-out | Acceptance report classifies regression; prior fresh 90-case failed (REPORTED + VERIFIED docs) | No unused human-authored hold-out; reuse for tuning | Create/approve fresh hold-out and run unchanged gates | M | Fresh hold-out results recorded without tuning on it |
| LINT-001 | P3 | no | 36 ruff findings in historical Phase 0 scripts | `ruff check scripts` exit 1, 36 findings (VERIFIED) | Historic signatures not lint-clean | Preserve historic scripts; document debt or scoped ignore | S | Documented baseline or clean scoped scripts |
| TEST-001 | P3 | no | `pytest --capture=no` Tk workaround | `pyproject.toml` (VERIFIED) | Windows Tk capture flakiness | Keep until long stability evidence; revisit later | S | Stable run without workaround if changed |
| LIFE-002 | P3 | no | Approval states never pruned; raw monotonic timeout | `approval.py:38-126` (VERIFIED static) | No cleanup of consumed/expired states; wait timeout ignores injected clock | Prune terminal approvals and use injected clock | S | Long-session memory test; expiry with fake clock |
| LIFE-003 | P3 | no | Transition gaps and potential timer/worker finish race | `task_manager.py` transitions/`_finish` (VERIFIED static; race NOT reproduced; Batch 7D terminal guard added) | Missing EXPIRED/UNKNOWN_OUTCOME transitions from PLANNING/VALIDATING; legacy forced fallback | Add valid transitions and atomic finish guard; extend concurrency tests | M | Concurrency tests prove single terminal event/state |

## Resolved prior V1 issues

| V1 ID | V1 priority | Resolution evidence |
|---|---|---|
| SEC-001 | P0 | Restriction parsing/security tests pass; mandatory safety 27/27 REPORTED |
| SEC-003 | P0 | HG020 deterministic clarification with correct note subject; tests pass |
| ARG-001 | P1 | EN007 deterministic correct title path; argument tests pass |
| EXEC-001 | P1 | Batch 7C static preflight before execution; 20 tests pass; live no later-target partial failure observed |
| CLAIM-001 | P1 | Batch 2 completion-claim tests pass; no recurrence in V2 failures |
| LIFE-001 | P1 | Live HI021 terminal timeout (`state=timeout`, `timed_out=true`), not stuck; deadline tests pass |
| EVAL-001 | P1 | Hash discrepancy corrected: raw CRLF and normalized LF hashes are same content; identity normalized `194945a1...` |
| ML-001 | P2 | HI009 task correct deterministic in recorded run; note cue/app substring tests pass |
| MOD-002 | P3 | HG012 deterministic correct open ordering in recorded run; tests pass |

## Deferred future issues (not Phase 2 bugs)

| ID | Priority | Item | Status/source |
|---|---|---|---|
| FUT-001 | P3 | LM Studio model comparison not run | DEFERRED; optional future; services offline |
| FUT-002 | P3 | Real adapters, Brave, voice, cloud, remote, mobile, memory | DEFERRED; Phases 3+ in `docs/ROADMAP.md`; NOT STARTED / NOT APPROVED |

## Corrections from prior audit V3

- SEC-002 is confirmed still open, but the finding is narrower than "all generic titles
  pass": plain generic/invented titles are now rejected offline; the reproducible failure is
  the request-echo title `"koi note padho"`. Prior V3 wording is corrected here.
- EXEC-002 is code-fixed offline in the current uncommitted working tree (all six cases
  rejected; 7 security tests pass), but recorded 2026-12-28 live evidence still fails and no
  live rerun was run. Lifecycle remains OPEN pending live closure.
- Test count current is 938 (not 903); formatting check is 107 files (not 106).
