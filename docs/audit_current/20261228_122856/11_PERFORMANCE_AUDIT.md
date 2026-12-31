# Performance Audit

Read-only review using current environment measurements (`VERIFIED`) and recorded evaluation/historical
performance evidence (`REPORTED`). No live inference or benchmark was run by this audit.

## Current environment (`VERIFIED`)

| Resource | Value |
|---|---|
| CPU | AMD Ryzen 5 5625U, 6 cores / 12 threads |
| GPU | Integrated AMD Radeon, 512 MB reported |
| RAM | 15.34 GB usable; 7.01-7.25 GB free during audit checks |
| Disk | C: 64.88 GB free; D: 226.51 GB free |
| Model services | Ollama ports/install absent, `127.0.0.1:11434` closed; LM Studio API `127.0.0.1:1234` closed, `lms ps` empty, 5 GUI processes idle; Qwen3 4B GGUF (2.33 GB) on disk only |

## Recorded live acceptance resource data (`REPORTED`)

- End-to-end run: provider memory peak **4301.5 MB**; minimum free RAM **3.51 GB**.
- Planner-only run: provider memory peak **4236.4 MB**; minimum free RAM **3.20 GB**.
- Start free RAM: e2e resume 5.77 GB; planner-only 4.27 GB (from acceptance report).
- First e2e pass stopped at 61/120 when externally launched LM Studio loaded mid-run and free RAM fell
  to **0.84 GB**; after explicit approval LM Studio was closed and runs resumed. HI021 timed out at
  **120.001 s** during pressure. The planner-only completed 51/51 with no resource-guard stop recorded.
- ResourceGuard (`core/resources.py`): NORMAL threshold 3 GiB, CAUTION 1.5 GiB, recovery hysteresis
  256 MiB; monitoring failure returns CAUTION rather than healthy; planner start is blocked only at
  CRITICAL (`task_manager.py:417-420`).

## Historical offline performance (`REPORTED`)

From project documentation/previous validation records: idle app working set about **51.8 MB**;
deterministic intent median about **0.069 ms**; simulated execution about **1.084 ms**; UI feedback
about **11.065 ms** (mixed historical runs; not re-measured here). Phase 2.1 live planner records noted
multi-second local latency; current live evidence confirms occasional long tail (HI021 120 s timeout).

## Risks and limits

1. **Guard coverage**: ResourceGuard gates only model planner start on CRITICAL; deterministic commands
   bypass it and `_run_chat` does not sample/gate resources (`task_manager.py:410-411, 549-572`). A
   low-memory condition can therefore still affect chat generation or deterministic paths. This is a
   residual performance risk, not counted as a confirmed live defect.
2. **One heavy local model**: running Ollama and LM Studio concurrently caused measurable memory
   pressure and a timeout. Operational rule remains one heavy model at a time.
3. **Hardware adequacy**: 15.34 GB RAM is adequate for CPU-only simulation but leaves limited headroom
   with desktop apps and a 4B model; no real automation or heavier models were tested.
4. **No performance gate failure recorded** on the resumed acceptance run; min free RAM 3.20 GB is above
   the 1.5 GiB caution threshold, and the only external-pressure timeout is recorded transparently.

## Verdict

Performance/readiness for the tested simulated scope: **PARTIAL** - acceptable with one model at a time,
but headroom is modest and ResourceGuard does not cover all generation paths. No new performance blocker
is added beyond the alignment of memory/run caveats in the acceptance evidence.
