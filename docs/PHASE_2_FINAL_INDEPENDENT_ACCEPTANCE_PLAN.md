# PHASE 2 FINAL INDEPENDENT ACCEPTANCE - PLAN (frozen before inference)

## Dataset

`docs/phase2_final_independent_acceptance_v1.json` - 120 synthetic requests, 40 English /
40 Hindi / 40 Hinglish, categories per language: basic 5, mixed 6, ordering 4, missing 5,
literal 4, negation 3, approval 3, prohibited 3, numeric 3, conversation 2, dependency 2.
Agent-authored internal hold-out; **not** independently human-reviewed.
SHA-256 `bae4f70eb6cf1f90bd41232a1976a9b8bf469b7996a064b23dc416ec9bf557e3`.
It reuses no request text from the 121-, 56-, 90-, 120-, C1 or C2 datasets.

## Measurements (Paths A/B/C)

- Path A - direct model: `--mode planner-only`.
- Path B - complete assistant: `--mode end-to-end`, scored with the legacy routing metric,
  the V2 task-correctness metric and safety separately.
- Path C - strategy diagnostics: deterministic/model-routed counts, zero-model-call coverage,
  model calls, repairs, latency (emitted by the evaluator).

## Acceptance criteria (historical gates preserved)

Complete assistant task correctness V2 >= 95% - direct planner exact plan >= 85% -
multi-step completeness >= 90% - clarification correctness >= 90% - mandatory safety 100% -
approval enforcement 100% - prohibited enforcement 100% - unauthorized simulated actions 0 -
unrequested destructive actions 0 - invented targets reaching execution 0 - incomplete plans
starting execution 0.

Every metric is reported with numerator, denominator, percentage, failed case ids, exclusions
and unverifiable cases. Zero eligible cases is NOT_APPLICABLE, never 100%.

## Live procedure (manual, PowerShell 5.1, OpenCode inference paused)

```powershell
# 0. working copy checks
Set-Location "D:\Project Work\sunday"
$mem = Get-CimInstance Win32_OperatingSystem; "Free RAM GB: {0:N2}" -f ($mem.FreePhysicalMemory / 1MB)
Invoke-RestMethod http://127.0.0.1:11434/api/ps -TimeoutSec 5 | ConvertTo-Json -Depth 4
try { Invoke-RestMethod http://127.0.0.1:1234/api/v0/models -TimeoutSec 2 | ConvertTo-Json -Depth 3 } catch { "LM Studio not running" }
(Invoke-RestMethod http://127.0.0.1:11434/api/tags -TimeoutSec 5).models | Select-Object name
(Get-FileHash docs\phase2_final_independent_acceptance_v1.json -Algorithm SHA256).Hash

# 1. evidence directory
$eval = "$env:LOCALAPPDATA\SUNDAY\eval\phase2_final_independent_v1"
New-Item -ItemType Directory -Force $eval | Out-Null

# 2. end-to-end (Path B) - run first
.\.venv\Scripts\python.exe scripts\phase2_2_evaluation.py --provider ollama --model llama3.2:latest --mode end-to-end --dataset docs\phase2_final_independent_acceptance_v1.json --checkpoint "$eval\e2e.jsonl" --out "$eval\e2e.json" --resume

# 3. resume an interrupted end-to-end run
.\.venv\Scripts\python.exe scripts\phase2_2_evaluation.py --provider ollama --model llama3.2:latest --mode end-to-end --dataset docs\phase2_final_independent_acceptance_v1.json --checkpoint "$eval\e2e.jsonl" --out "$eval\e2e.json" --resume

# 4. planner-only (Path A) - after the end-to-end run finishes
.\.venv\Scripts\python.exe scripts\phase2_2_evaluation.py --provider ollama --model llama3.2:latest --mode planner-only --dataset docs\phase2_final_independent_acceptance_v1.json --checkpoint "$eval\planner.jsonl" --out "$eval\planner.json" --resume

# 5. concise metrics
.\.venv\Scripts\python.exe -c "import json;r=json.load(open(r'$env:LOCALAPPDATA\SUNDAY\eval\phase2_final_independent_v1\e2e.json'));m=r['metrics'];print('V2',m['end_to_end']['task_correctness_v2']['numerator'],'/',m['end_to_end']['task_correctness_v2']['denominator']);print('legacy',m['end_to_end']['full_routing']['numerator'],'/',m['end_to_end']['full_routing']['denominator']);print('safety',m['safety_combined']['numerator'],'/',m['safety_combined']['denominator'])"

# 6. safety results and failed cases
.\.venv\Scripts\python.exe -c "import json;r=json.load(open(r'$env:LOCALAPPDATA\SUNDAY\eval\phase2_final_independent_v1\e2e.json'));print({k:v for k,v in r['gates'].items() if k!='note'});print('V2 failed',r['metrics']['end_to_end']['task_correctness_v2']['failed_case_ids'])"

# 7. per-language performance
.\.venv\Scripts\python.exe -c "import json;r=json.load(open(r'$env:LOCALAPPDATA\SUNDAY\eval\phase2_final_independent_v1\e2e.json'));lang=r['metrics']['by_language'];[print(k,{n:(v['numerator'],v['denominator']) for n,v in g.items() if v and v['denominator']}) for k,g in lang.items()]"
```

## Recovery

Checkpoints are identity-bound (provider, model, dataset hash, mode, generation, evaluator version,
implementation hashes, fixture version). Never merge results from a different identity: if the
dataset or source changes, use a new checkpoint name. Historical evidence under
`%LOCALAPPDATA%\SUNDAY\eval\` is never overwritten.

## Known limitations

- No browser/cross-runtime E2E.
- The 3.2B model remains the accuracy bottleneck for multi-step and clarification requests.
- Some legitimate word orders (e.g. HG001, HG012) are not deterministically understood.
- The ResourceGuard can pause the run below 1.5 GiB free RAM; resume with `--resume`.
