$frontendRoot = Join-Path $PSScriptRoot "frontend-vue"
$frontendIndex = Join-Path $frontendRoot "dist\index.html"
if (-not (Test-Path -LiteralPath $frontendIndex)) {
    if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
        throw "Node.js/npm not found."
    }
    Push-Location $frontendRoot
    try {
        npm.cmd install
        if ($LASTEXITCODE -ne 0) { throw "Vue dependency installation failed." }
        npm.cmd run build
        if ($LASTEXITCODE -ne 0) { throw "Vue frontend build failed." }
    } finally {
        Pop-Location
    }
}
$env:PYTHONPATH = Join-Path $PSScriptRoot "backend"
$env:_MNE_FAKE_HOME_DIR = Join-Path $PSScriptRoot "data\mne-config"
$env:MPLCONFIGDIR = Join-Path $PSScriptRoot "data\matplotlib-config"
& (Join-Path $PSScriptRoot ".venv\Scripts\python.exe") -m uvicorn app.fullstack_app:app --host 127.0.0.1 --port 8020

