$ErrorActionPreference = "Stop"
Write-Host "=== PolicyPulse AI setup ===" -ForegroundColor Cyan
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw "Python launcher not found. Install Python 3.11 first." }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { throw "Node.js not found. Install Node.js LTS first." }
if (-not (Test-Path "backend\.venv")) { py -3.11 -m venv backend\.venv }
& "backend\.venv\Scripts\python.exe" -m pip install --upgrade pip
& "backend\.venv\Scripts\python.exe" -m pip install -r backend\requirements.txt
Push-Location frontend
npm install
Pop-Location
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }
Write-Host "Setup complete. Run .\scripts\start.ps1" -ForegroundColor Green
