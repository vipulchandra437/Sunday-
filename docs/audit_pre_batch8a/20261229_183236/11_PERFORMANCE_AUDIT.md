# Performance Audit

## Current machine state (`VERIFIED`, 2026-12-29)

- Windows 11 Home Single Language 10.0.26300 64-bit; AMD Ryzen 5 5625U 6C/12T; AMD Radeon
  integrated 512 MB.
- RAM total 16,085,040 KB (~15.34 GB); free 8,475,632 KB (~8.08 GB) during audit.
- Disk: C: 69,538,017,280 bytes free (~64.8 GB); D: 239,955,501,056 bytes free (~223.5 GB).
- Python 3.12.10; no Ollama server on 11434 and no LM Studio server on 1234 during audit;
  LM Studio GUI processes present, no `ollama` process.
- Offline test suite wall/JUnit time: 31.920 s for 938 tests.

## Recorded live performance (2026-12-28, REPORTED; not rerun)

| Metric | End-to-end (120 cases) | Planner-only (51 cases) |
|---|---|---|
| Provider / model | ollama / llama3.2:latest | ollama / llama3.2:latest |
| Memory samples | 897 | 1,895 |
| Peak provider process memory | 4,301.5 MB | 4,236.4 MB |
| Minimum system free RAM | 3.51 GB | 3.20 GB |
| Low-memory warning (1.5 GB) | Not triggered | Not triggered |
| ResourceGuard stop | No (recorded report; resumed run) | No |
| Model calls | 81 total (63 cases zero calls) | 61 total (41 one call, 10 repair) |
| Latency | min 0.001 s, median 0.009 s, p95 32.674 s, max 120.001 s (HI021), mean 8.037 s | median 7.125 s, max 186.214 s, mean 19.073 s (report p95 164.294 s) |

- First e2e pass was stopped by ResourceGuard at 0.84 GB free RAM after LM Studio loaded a
  model externally; it paused before HI022 and coincided with HI021 timeout at 120.001 s
  (state timeout, 2 model calls, not retried/excluded). After explicit user approval the
  external LM Studio processes were closed and the run resumed from checkpoint to 120/120.
- ResourceGuard behavior verified from tests/docs: normal >= 3 GiB, caution >= 1.5 GiB,
  critical < 1.5 GiB, recovery margin 256 MiB; critical blocks new heavy inference only,
  never unloads models or changes settings. It gates planner/model calls, not deterministic
  paths or chat.
- Historical offline micro-benchmarks (REPORTED, not rerun this audit): idle app ~51.8 MB,
  UI feedback ~11.065 ms, intent ~0.069 ms, simulated exec ~1.084 ms.

## Audit observations

- No performance regression can be attributed to Batch 8A offline changes; offline suite
  passes in 31.92 s.
- Main live latency risk is local model inference: planner max 186.214 s and timeout under
  memory pressure; current quality gates remain failed regardless of speed.
- No benchmark or load test was run during this read-only audit; no model was loaded or
  unloaded.
