$env:PYTHONPATH = Join-Path $PSScriptRoot "backend"
& (Join-Path $PSScriptRoot ".venv\Scripts\python.exe") -m app.real_results_server

