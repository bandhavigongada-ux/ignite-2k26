$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root'; & '$root\backend\.venv\Scripts\Activate.ps1'; uvicorn app.main:app --app-dir '$root\backend' --reload --host 127.0.0.1 --port 8000"
Start-Sleep -Seconds 2
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\frontend'; npm run dev"
Start-Sleep -Seconds 3
Start-Process "http://127.0.0.1:5173"
Write-Host "PolicyPulse AI: http://127.0.0.1:5173" -ForegroundColor Cyan
Write-Host "API docs: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
