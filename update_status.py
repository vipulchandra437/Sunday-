#!/usr/bin/env python3
path = r'D:\Project Work\sunday\docs\PHASE_STATUS.md'
with open(path, 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

old = """Batch 8A status: **PASS OFFLINE** (2026-12-29) - EXEC-002 preserved/verified offline; SEC-002 title grounding, SEC-004 wildcard/`file.list` directory grounding and SEC-006 activity privacy fixed with failing-first tests; **1009 passed** in three consecutive offline runs; pip/ruff/format clean; live verification NOT RUN; Phase 2 remains **CONDITIONAL**."""

new = old + """

Batch 8E status: **PASS OFFLINE** (2026-12-30) - Regression recovery/baseline restoration. 1017 tests collected; baseline captured (63 real failures, 0 errors, 0 skipped) then fixed (browser dependency, wildcard/grounding, file.list directory, echo-title, list cue, clarification resolver guard). Venv pip/ruff/format clean. Three consecutive full offline runs: **1017 passed, 0 failed, 0 errors, 0 skipped** (`batch8e_run1-3.xml`). Phase 2 remains **CONDITIONAL** (manual GUI + fresh independent hold-out still pending)."""

if old in content:
    content = content.replace(old, new)
    with open(path, 'w', encoding='utf-8', errors='replace') as f:
        f.write(content)
    print('UPDATED')
else:
    print('NOT FOUND')