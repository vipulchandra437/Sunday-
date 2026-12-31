# 11_PERFORMANCE_AND_RESOURCE_AUDIT

## Offline measured performance (REPORTED from Batch 8H offline facts)

- Intent median: 0.069 ms
- Simulated execution median: 1.084 ms
- UI feedback median: 11.065 ms
- Idle app: ~51.8 MB

## Resource limits (VERIFIED source/tests)

- Context budget: system <= 400, history <= 1200, untrusted <= 1500, output reserve <= 600 tokens (4096 total).
- ResourceGuard: critical level when free RAM < 1.5 GB; blocks new inference.
- Single heavy model rule; LM Studio CPU-only, localhost only.

## Free RAM at audit time

~7.4 GB available (Get-Counter). LM Studio endpoint unreachable from this audit session (connection refused), so live performance could not be re-measured here.
