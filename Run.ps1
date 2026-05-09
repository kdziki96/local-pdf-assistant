$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$pythonExe = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $pythonExe)) {
    throw "The local Python environment was not found. Run .\Install.ps1 first."
}

Set-Location $root
Write-Host "Starting PDF Knowledge Assistant..."
Write-Host "Open this address in your browser: http://localhost:8000"
& $pythonExe app.py
