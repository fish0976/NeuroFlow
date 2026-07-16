@echo off
set "PYTHONPATH=%~dp0backend"
set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo Missing .venv. Run: python -m venv .venv
  exit /b 1
)
"%PYTHON%" -m app.complete_server
