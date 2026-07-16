$env:PYTHONPATH = Join-Path $PSScriptRoot "backend"
$env:_MNE_FAKE_HOME_DIR = Join-Path $PSScriptRoot "data\mne-config"
$env:MPLCONFIGDIR = Join-Path $PSScriptRoot "data\matplotlib-config"
& (Join-Path $PSScriptRoot ".venv\Scripts\python.exe") -m uvicorn app.fullstack_app:app --host 127.0.0.1 --port 8020

