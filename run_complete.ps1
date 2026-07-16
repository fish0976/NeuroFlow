$env:PYTHONPATH = Join-Path $PSScriptRoot "backend"
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    throw "Missing .venv. Run: python -m venv .venv"
}
& $python -m app.complete_server
