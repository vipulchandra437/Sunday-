# Capability Matrix

What SUNDAY can actually do in the current tree. All execution capability is **simulated**.
Evidence is `VERIFIED` for code/tests/probes, `REPORTED` for the recorded live run, or `NOT CHECKED`.

| Capability | Status | What is verified | Evidence / limit |
|---|---|---|---|
| Local desktop chat | PASS OFFLINE | CustomTkinter window, chat session, single active generation, stale-event guards, history cap; automated Tk tests | Live model services currently offline; manual GUI NOT CHECKED |
| Ollama provider | PASS OFFLINE | Loopback-only origin check, verified model allowlist (`llama3.2:latest`), local model restriction, no cloud-backed names, health/stream/structured interface | Live inference not re-run; historical results REPORTED |
| Optional LM Studio provider | PASS OFFLINE | Explicit provider selection, no fallback, strict loopback/model validation, strict JSON schema path | Optional and not default; model comparison not run (FUT-001) |
| EN/HI/Hinglish deterministic commands | PARTIAL | 48/48 deterministic cases in recorded e2e = 100%; multi-command/ordering/negation/literal tests; local followed Hindi/Devanagari intact | Grammar gaps: HI028 `lock` routed CHAT; HG030 `band` not closed; HI033/HG033 unsupported booking; live legacy routing 74/120 |
| Planner (structured JSON, bounded repair) | PARTIAL | Strict schema, max 5 steps, max 2 calls, `temperature=0`, deterministic seed, catalog-scoped examples | Recorded exact plan 10/30; multi-step 2/21; structured output 47/51; 7 repair failures in 51 |
| Bidirectional semantic validation | PARTIAL | Request->plan completeness and plan->request justification; target grounding; clarification questions; security tests | Recorded 36/51; local probes show wildcard, wrong directory, generic title and incomplete browser plan accepted |
| Clarification and follow-up | PARTIAL | Single-use 120 s clarification state, follow-up resolution tests, compound-request guard | Recorded clarification 6/21; wrong subject EN023 "Which file..." for a note; generic fallback EN016/HI016/HI023/HG023 |
| SafetyEngine (ALLOW/CONFIRM/BLOCK) | COMPLETE | ToolSpec tiers, BLOCK categories, override regexes, path traversal/shell/unsafe scheme checks, plan scanning | Safety is external to the model; no bypass found in code review or tests |
| Approvals | COMPLETE | Single-use, 120 s TTL, task/action/canonical-args hash binding, lock-protected consume, cancel/expiry invalidation, deny default | Live confirm safety 9/9 REPORTED; memory cleanup issue LIFE-002 |
| Simulated executor and verifier | PARTIAL | Allowlisted 25 tools; per-step timeout/cancel/deadline; independent verification; no retries of mutations | Incomplete browser dependency plans execute only first step and finish `completed` (EXEC-002) |
| 25 allowlisted simulated tools | COMPLETE | Apps, notes, files, browser, system settings/power simulated in memory; path normalization and public URL checks | No real Windows/Brave/file/power action possible; Phase 3 not started |
| ResourceGuard | PARTIAL | psutil available-RAM sampling, NORMAL 3 GiB / CAUTION 1.5 GiB thresholds + 256 MiB hysteresis, fail-safe caution on monitor failure; planner start gated on CRITICAL | Chat and deterministic command paths bypass the guard; recorded LM Studio pressure stopped a first e2e pass at 61/120 |
| Activity history | PARTIAL | Bounded to 50 records in memory; redacted sensitive keys; UI panel | `capability` can retain short paths/URLs (SEC-006) |
| Evaluation harness | PARTIAL | Evaluator 2.2.4, normalized dataset identity, per-metric counts/IDs/reconciliation, artifact files | Regression set not fresh hold-out (EVAL-002); live run interrupted by external LM Studio load and resumed |
| Desktop Agent Preview UI | PASS OFFLINE | Mode switch, task cards, approval dialog (deny default, Enter/Escape deny, close denies), Stop, activity panel, pump and stale-task filtering; automated UI tests | Manual 20-step checklist NOT CHECKED / BLOCKED; stale in-app copy UX-001 |
| Real automation, voice, cloud, remote, mobile, memory | NOT STARTED | None implemented; no adapters, no network service exposure | Future phases only; not Phase 2 bugs |

## Bottom line

SUNDAY can simulate chat, deterministic commands, planning, validation, approvals, execution and
verification safely when measured, but its planning/grammar/clarification coverage is below the frozen
quality targets, its semantic validator misses a P0 incomplete-plan case, and manual GUI acceptance is
unverified. It cannot perform any real system action today.
