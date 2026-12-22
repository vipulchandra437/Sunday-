# Performance Audit

Only existing measurements are used; nothing was benchmarked in this audit.

## Hardware
Windows 11 laptop, AMD Ryzen 5 5625U (6C/12T), ~16 GB RAM, integrated Radeon, CPU-only inference, Ollama `llama3.2:latest`, 4096-token context.

## Measured (from project evidence)
| Measure | Value | Source |
|---|---|---|
| Idle desktop app memory | ~51.8 MB | `docs/phase2_2_performance.json` |
| UI feedback median | 11.065 ms | same |
| Deterministic intent median | 0.069 ms | same |
| Simulated execution median | 1.084 ms | same |
| Provider peak process memory | 3.5-4.2 GB (live runs) | evaluation JSONs |
| Minimum available RAM | 0.23-2.9 GB depending on other apps | evaluation JSONs |
| Planner median | 3.95-10.48 s | evaluation JSONs |
| Planner p95 | 6.85-30.74 s | evaluation JSONs |
| Planner max | 175.9 s (one repair under load) | 121-case run |
| End-to-end median / p95 / max | ~1-9 s / ~13-49 s / ~72 s | evaluation JSONs |

## Analysis
- Deterministic routing is effectively free (sub-millisecond); the cost is model generation.
- Planner latency is dominated by CPU prompt processing and output tokens; a repair doubles it.
- Long chat answers are the slowest user-visible path (up to ~72 s at the 600-token cap).
- 4096 context is appropriate; larger context would raise memory and latency on this laptop.
- Memory pressure during loaded-model runs is the main operational risk (ResourceGuard now pauses safely).
- One heavy model at a time is enforced by the evaluator and documented.

## Improvement opportunities (no hardware/model change)
1. Deterministic coverage reduces model calls (already 58/58 on the 121 set).
2. Cap chat output length or stream with a visible budget.
3. Keep single-flight inference and avoid concurrent benchmarks.
4. Consider a shorter planner prompt for the most common categories (already catalog-scoped).

## Not measured
Cold vs warm inference per case, thread count under long sessions, and disk paging - no new measurements were made.
