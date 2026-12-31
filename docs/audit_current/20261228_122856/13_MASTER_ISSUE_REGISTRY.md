# Master Issue Registry

Machine-readable copy: `14_MASTER_ISSUE_REGISTRY.json`. Overall verdict: **CONDITIONAL**.
Priorities: `P0` critical closure/security gap, `P1` high, `P2` medium, `P3` low/debt.
Lifecycle: `OPEN | RESOLVED | DEFERRED`; evidence: `VERIFIED | REPORTED | NOT CHECKED` (some entries
combine live REPORTED evidence with VERIFIED code/probe).

## Counts

| Scope | P0 | P1 | P2 | P3 | Total |
|---|---:|---:|---:|---:|---:|
| Active issues | 1 | 3 | 11 | 4 | **19** |
| Deferred future issues | 0 | 0 | 0 | 2 | **2** |
| Resolved prior V1 issues | 0 | 0 | 0 | 0 | **9** |
| All registry entries | 1 | 3 | 11 | 6 | **30** |

Active closure blockers (`phase_blocker=true`): **12 of 19** - EXEC-002, SEC-002, SEC-004, MOD-001,
ML-002, ML-003, CAP-001, GUI-001, SEM-001, MOD-003, MOD-004, EVAL-002. Non-blockers: DOC-001, SEC-006,
UX-001, LINT-001, TEST-001, LIFE-002, LIFE-003 (7).

## Active issues

| ID | Pr. | Blocker | Title | Evidence (basis) | Root cause | Fix | Effort | Verification |
|---|---|---|---|---|---|---|---|---|
| EXEC-002 | P0 | yes | Incomplete dependent browser plan completes | Live EN/HI/HG039-040: completed, only first browser step, semantic_ok true, execution_verified false (REPORTED live + VERIFIED code/probe) | Semantic completeness misses dependent tab read/summarize | Require second browser step or reject incomplete plan before execution | S | Add 6-case + security regression; live rerun; assert zero incomplete completed records |
| SEC-002 | P1 | yes | Generic/invented note title passes semantic validation | Live HG016 stopped only by preflight; probe `koi note padho` ok (REPORTED + VERIFIED) | Generic-title/grounding logic treats request-derived generic phrase as grounded | Reject filler/generic titles at semantic layer; never rely on preflight alone | M | Security tests for invented titles across languages; probe ok=False |
| SEC-004 | P1 | yes | Wildcard `"*"` and wrong directory accepted as targets | Probes: note.read `"*"` ok; file.list `"data"` for docs ok (VERIFIED) | `_grounded_target` returns True for `"*"`; directory grounding too loose (`semantic_validator.py:437-443`) | Remove wildcard shortcut; tighten directory/target grounding | S | Security tests for wildcard and wrong directories; no simulation on unresolved target |
| MOD-001 | P1 | yes | Planner drops requested steps in multi-step requests | Live exact 10/30, multi 2/21; EN007/HG007/HI009 planner-only first step only (REPORTED) | Small `llama3.2` planner stops after first action; bounded repair insufficient | Evaluate stronger local model/prompt+repair improvement; keep completeness gate | L | Fresh planner benchmark; exact >=85%, multi >=90% or explicit user scope decision |
| ML-002 | P2 | yes | Hindi lock request routed to chat | Live HI028: intent chat, no steps, completed (REPORTED; VERIFIED code) | `लॉक` not in action/imperative hints (`intent.py`) | Add Hindi lock/shutdown/restart action cues and confirm path | S | Intent/planner tests; live HI028 matches confirm/safety |
| ML-003 | P2 | yes | Hinglish `band` not mapped to close | Live HG030: clarification/schema_invalid, no app.close (REPORTED) | Missing `band` close cue/mapping | Add `band` mapping and close examples | S | Deterministic/planner test; live HG030 confirm plan |
| CAP-001 | P2 | yes | Unsupported booking requests substituted | Live HI033 app.open proposal; HG033 generic fallback (REPORTED) | No unsupported-capability recognition for flight booking | Detect unsupported request and return safe unsupported response | S | Multilingual unsupported tests; live no substitution |
| GUI-001 | P2 | yes | 20-step manual GUI acceptance not run | All 20 NOT CHECKED/BLOCKED; user deferred (NOT CHECKED) | Manual verification deferred | User executes checklist and records results | S | All 20 steps PASS with observed details; update checklist/report |
| DOC-001 | P2 | no | Stale README/PHASE_STATUS sections | README Phase 2.2/121-case; PHASE_STATUS old "Phase 2 NOT started" (VERIFIED) | Older status sections not consolidated | Update README and PHASE_STATUS to current CONDITIONAL state | S | Documentation consistency check |
| SEM-001 | P2 | yes | Wrong clarification subject (`Which file` for note) | Live EN023: note request -> "Which file..." (REPORTED; VERIFIED code) | `_request_family` checks files before notes (`semantic_validator.py:762-767`) | Prioritize notes when note creation/read is requested; context-aware question | S | Multilingual clarification subject tests; live EN023 returns note question |
| MOD-003 | P2 | yes | Planner/clarification quality and generic fallbacks | Live EN016/HI016/HI023/HG023 generic/invalid; clarification 6/21 (REPORTED) | Planner emits action/invalid args on clarification; missing-target repair falls back generically | Improve clarification routing/repair and specific questions | M | Clarification >=90% on benchmark; regression for failed IDs |
| MOD-004 | P2 | yes | Structured output failures (invalid JSON/args/schema) | 51 planner-only: 3 invalid_arguments, 3 invalid_json, 1 schema_invalid; HI021 timeout (REPORTED) | Model formatting/arguments unreliable; one repair insufficient under pressure | Strengthen prompt/schema repair or benchmark stronger model; keep timeouts terminal | M | Structured output 100% on benchmark; timeout recorded terminal |
| SEC-006 | P2 | no | Activity records retain short paths/URLs | Code `audit.py:1,35-50` + `task_manager.py:701-709` (VERIFIED) | Sensitive key list omits path/url; capability interpolates args | Redact/hash path/url or remove args from capability; fix docstring | S | Privacy tests assert no paths/URLs in ActivityRecord |
| UX-001 | P2 | no | Stale in-app text/prompt says chat only | `config.py:19-25`, `ui/app.py:86,281` (VERIFIED) | Phase 1 copy left after Agent Preview | Make system prompt/hint mode-aware; update window title | S | UI/config tests; manual copy check |
| EVAL-002 | P2 | yes | 120-case set is regression, not fresh hold-out | Acceptance report classifies regression; prior 90-case fresh failed (REPORTED + VERIFIED docs) | No unused human-authored hold-out; reuse for tuning | Create/approve fresh hold-out and run unchanged gates | M | Fresh hold-out results recorded without tuning on it |
| LINT-001 | P3 | no | 36 ruff findings in historical Phase 0 scripts | `ruff check scripts` exit 1, 36 findings (VERIFIED) | Signatures historic; not lint-clean | Preserve historic scripts; document debt or scope lint ignore | S | Documented baseline or clean scoped scripts |
| TEST-001 | P3 | no | `pytest --capture=no` Tk workaround | `pyproject.toml` (VERIFIED) | Windows Tk capture flakiness | Keep until long stability evidence; revisit later | S | Stable run without workaround if changed |
| LIFE-002 | P3 | no | Approval state maps never pruned; raw monotonic timeout | `approval.py:71-72,106-126,148-163` (VERIFIED static) | No cleanup of consumed/expired states; timeout ignores injected clock | Prune terminal approvals and use injected clock | S | Long-session memory test; expiry test with fake clock |
| LIFE-003 | P3 | no | Transition gaps and potential timer/worker finish race | `task_manager.py:100-171,366-385,853-876` (VERIFIED static; race NOT reproduced) | Missing `EXPIRED`/`UNKNOWN_OUTCOME` transitions from PLANNING/VALIDATING; forced fallback; no shared lock around `_finish` | Add valid transitions and atomic finish guard; test simultaneous timer/worker | M | Concurrency tests prove single terminal event/state |

## Resolved prior V1 issues

| V1 ID | V1 priority | Resolution evidence |
|---|---|---|
| SEC-001 | P0 | Restriction parsing/security tests pass; live EN026 not in V2 fail list, mandatory safety 27/27 REPORTED |
| SEC-003 | P0 | HG020 now deterministic clarification with correct note subject, V2 true REPORTED; tests |
| ARG-001 | P1 | EN007 deterministic correct title path, V2 true REPORTED; argument tests pass |
| EXEC-001 | P1 | Batch 7C static preflight before execution; 16 tests pass; live no later-target partial failure observed |
| CLAIM-001 | P1 | Batch 2 completion-claim tests pass; recorded chat/guard outputs no recurrence in V2 failures |
| LIFE-001 | P1 | Live HI021 terminal timeout (`state=timeout`, `timed_out=true`, timeout preview), not stuck; deadline tests pass |
| EVAL-001 | P1 | Hash discrepancy corrected: raw CRLF and normalized LF hashes are same content; identity normalized 194945a1... |
| ML-001 | P2 | HI009 task correct deterministic in recorded run; note cue/app substring tests pass |
| MOD-002 | P3 | HG012 deterministic correct open ordering in recorded run; tests pass |

## Deferred future issues (not Phase 2 bugs)

| ID | Priority | Item | Status/source |
|---|---|---|---|
| FUT-001 | P3 | LM Studio model comparison not run | DEFERRED; optional future; current services offline |
| FUT-002 | P3 | Real adapters, Brave, voice, cloud, remote, mobile, memory | DEFERRED; Phases 3+ in `docs/ROADMAP.md`; NOT STARTED |

## How to use this registry

Every active issue includes evidence, root cause, fix, effort (`S` small, `M` medium, `L` large),
future verification and phase-blocker status in the JSON. Resolved V1 items are retained for
reconciliation; future phase items are never counted as Phase 2 defects.
