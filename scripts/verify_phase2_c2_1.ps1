# Requires Windows PowerShell 5.1 and the project-local .venv.
# Resumes/executes the focused C2.1 evaluations sequentially with checkpoints.
$ErrorActionPreference = "Stop"

$project = "D:\Project Work\sunday"
$dataset = Join-Path $project "docs\phase2_c2_focused_dataset.json"
$eval = Join-Path $env:LOCALAPPDATA "SUNDAY\eval\phase2_c2_1"
$python = Join-Path $project ".venv\Scripts\python.exe"
$script = Join-Path $project "scripts\phase2_2_evaluation.py"

if (-not (Test-Path (Join-Path $project "pyproject.toml"))) { throw "Not the SUNDAY project: $project" }
if (-not (Test-Path $python)) { throw "Project virtual environment missing: $python" }
if (-not (Test-Path $dataset)) { throw "Focused dataset missing: $dataset" }
if (-not (Test-Path $script)) { throw "Evaluator missing: $script" }
Set-Location $project
New-Item -ItemType Directory -Force $eval | Out-Null

$free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
Write-Host ("Available RAM: {0:N2} GB" -f $free)
if ($free -lt 1.5) { throw "Less than 1.5 GB free RAM; the ResourceGuard would pause inference. Close other apps first." }

try {
    $tags = Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 5
} catch {
    throw "Ollama is not reachable at http://127.0.0.1:11434"
}
if (-not ($tags.models | Where-Object { $_.name -eq "llama3.2:latest" })) {
    throw "Model llama3.2:latest is not installed in Ollama"
}
$loaded = (Invoke-RestMethod "http://127.0.0.1:11434/api/ps" -TimeoutSec 5).models
$others = $loaded | Where-Object { $_.name -ne "llama3.2:latest" }
if ($others) { throw "Another Ollama model is loaded; one heavy model at a time." }
try { Invoke-RestMethod "http://127.0.0.1:1234/api/v0/models" -TimeoutSec 2 | Out-Null; throw "LM Studio appears to be running; it must stay inactive." } catch [System.Net.WebException] { } catch { if ($_.Exception.Message -like "*LM Studio*") { throw } }

$common = @("--provider", "ollama", "--model", "llama3.2:latest", "--dataset", $dataset, "--resume")
Write-Host "`n[1/2] Direct planner (planner-only)..."
& $python $script @common --mode planner-only --checkpoint "$eval\focused_planner.jsonl" --out "$eval\focused_planner.json"
if ($LASTEXITCODE -ne 0) { throw "Planner evaluation failed with exit code $LASTEXITCODE" }

Write-Host "`n[2/2] Complete system (end-to-end)..."
& $python $script @common --mode end-to-end --checkpoint "$eval\focused_e2e.jsonl" --out "$eval\focused_e2e.json"
if ($LASTEXITCODE -ne 0) { throw "End-to-end evaluation failed with exit code $LASTEXITCODE" }

Write-Host "`nDone. Results:"
Get-ChildItem $eval -Filter *.json | ForEach-Object { Write-Host ("  {0}" -f $_.FullName) }
