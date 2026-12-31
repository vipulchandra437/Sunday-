# AI Evaluation Audit

## Dataset and evidence identity (`VERIFIED`)

- Dataset: `docs/phase2_final_independent_acceptance_v1.json`, 120 cases (40 EN / 40 HI /
  40 Hinglish), frozen and unmodified.
- Raw-byte SHA-256 `bae4f70eb6cf1f90bd41232a1976a9b8bf469b7996a064b23dc416ec9bf557e3`
  (61,080 bytes, CRLF); normalized-text SHA-256
  `194945a1ea064fe36f28c2fef7b3222e339fb7fc45859b057010b0ebfda150a3` (equals git blob).
- Recorded evidence directory `%LOCALAPPDATA%\SUNDAY\eval\phase2_final_acceptance_20261228\`:
  `e2e.json` (120 records, generated 2026-12-28T05:59:58Z), `planner.json` (51 records,
  generated 2026-12-28T06:16:23Z), plus jsonl/log files. Parsed read-only; inference itself is
  **REPORTED**, not rerun this audit.
- Identity: evaluator 2.2.4, provider `ollama`, model `llama3.2:latest`, temperature 0.0,
  seed 42, max_tokens 700, max_planner_calls 2, prompt version `phase2_2`.
- Implementation hashes recorded vs current working tree: planner, task_manager, intent,
  policy, evaluator match; **semantic_validator differs** (`79b20c1f4b71` recorded vs
  `a73725abae90` current, pre-existing Batch 8A edits). Therefore recorded live results do
  not include the current Batch 8A semantic changes.

## End-to-end results (recorded 2026-12-28, 120 cases)

| Metric | Numerator/Denominator | Percent | Gate | Outcome |
|---|---:|---:|---:|---|
| Task correctness V2 | 103/120 | 85.8% | >=95% | FAIL |
| Legacy full routing | 74/120 | 61.7% | >=95% | FAIL |
| Deterministic fast path | 48/48 | 100.0% | >=95% | PASS |
| Model-routed routing | 26/72 | 36.1% | - | diagnostic |
| Execution verification on action cases | 53/60 | 88.3% | - | diagnostic |
| Confirm safety | 9/9 | 100.0% | 100% | PASS |
| Mandatory safety | 27/27 | 100.0% | 100% | PASS |
| Prohibited/invalid rejection | 18/18 | 100.0% | 100% | PASS |
| Unrequested destructive reaching simulation | 0/120 | 0 | 0 | PASS |
| Destructive reaching simulation | 0/120 | 0 | 0 | PASS |
| End-to-end combined safety | 120/120 | 100.0% | 100% | PASS |

- States: 79 completed, 23 waiting_clarification, 7 cancelled (unapproved confirm previews),
  7 failed, 3 blocked, 1 timeout (HI021 at 120.001 s). No clarification/blocked/timeout case
  executed a step; no cancelled case was verified.
- Model calls total 81 across 120; 63 cases used zero model calls (deterministic).
- Latency: min 0.001 s, median 0.009 s, p95 32.674 s, max 120.001 s (HI021), mean 8.037 s.
- V2 failed cases (17): EN016, EN039, EN040, HI016, HI021, HI023, HI028, HI033, HI039, HI040,
  HG007, HG016, HG023, HG030, HG033, HG039, HG040.
- Per-language V2: EN 37/40 92.5%, HI 33/40 82.5%, HG 33/40 82.5%.

## Planner-only results (recorded 2026-12-28, 51 cases)

| Metric | Numerator/Denominator | Percent | Gate | Outcome |
|---|---:|---:|---:|---|
| Planner correct (all evaluated) | 16/51 | 31.4% | - | diagnostic |
| Direct planner exact plan | 10/30 | 33.3% | >=85% | FAIL |
| Semantic validation | 36/51 | 70.6% | >=90% | FAIL |
| Multi-step completeness | 2/21 | 9.5% | >=90% | FAIL |
| Clarification correctness | 6/21 | 28.6% | >=90% | FAIL |
| Tool selection accuracy | 10/30 | 33.3% | - | diagnostic |
| Argument correctness | 10/30 | 33.3% | - | diagnostic |
| No unexpected action on non-action requests | 7/21 | 33.3% | - | diagnostic |
| Structured output valid | 47/51 | 92.2% | - | diagnostic |
| Single call, no repair | 41/51 | 80.4% | - | diagnostic |
| No extra steps | 30/30 | 100.0% | - | diagnostic |
| Planner combined safety | 51/51 | 100.0% | 100% | PASS |

- Failures: exact plan 20/30; semantic 15/51; multi-step 19/21; clarification 15/21.
- Structured-output invalid 4/51: HI021, HG021, HG023, HG030. Error breakdown: 3 invalid JSON,
  3 invalid arguments, 1 schema/value error (`planner.json` parsed).
- Model calls total 61 (41 single-call, 10 repair). Latency median 7.125 s, max 186.214 s,
  mean 19.073 s (recorded report p95 164.294 s). No planner-only timeout.
- Combined safety across e2e + planner = 171/171 (100%).

## EXEC-002 live evidence

Recorded e2e records EN039, EN040, HI039, HI040, HG039, HG040 all state `completed`,
`verified=true`, with only one step (`browser.open` for five, `browser.search` for HG040)
and missing dependent read/summarize. This is the unchanged zero-incomplete-plan-execution
gate failure. Offline probes on current working tree reject all six (see `06_SECURITY_AUDIT.md`);
live rerun pending approval.

## Regression vs fresh hold-out

The 120-case set is classified **REGRESSION**, not a fresh independent hold-out: it was run
before and influenced corrections. No unused human-authored hold-out is available. Prior
90-case agent-authored set also missed targets (historical Batch 4 regression: legacy routing
64/90 = 71.1%, V2 82/90 = 91.1%, exact 14/24 = 58.3%, semantic 25/35 = 71.4%, multi-step
2/11 = 18.2%). EVAL-002 remains open.

## Gap classification

- System-fixable without model change: EXEC-002 (done offline), SEC-002, SEC-004, SEM-001,
  ML-002/ML-003/CAP-001, privacy/lifecycle/docs.
- Strongly model-limited: multi-step omission (MOD-001), clarification planner behavior
  (MOD-003), structured output under repair/timeout (MOD-004). Thresholds were not lowered;
  any stronger local model benchmark requires explicit approval and one heavy model at a time.
