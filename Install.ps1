param(
	[switch]$SkipModelDownload
)

$ErrorActionPreference = "Stop"
$projectRoot = $PSScriptRoot

$venvPath = Join-Path $projectRoot ".venv"
$docsPath = Join-Path $projectRoot "docs"
$pythonExe = Join-Path $venvPath "scripts\python.exe"
$pipExe = Join-Path $venvPath "scripts\pip.exe"
$chatModel = if ($env:OLLAMA_CHAT_MODEL) { $env:OLLAMA_CHAT_MODEL } else { "llama3.2" }
$embedModel = if ($env:OLLAMA_EMBED_MODEL) { $env:OLLAMA_EMBED_MODEL } else { "embeddinggemma" }
$ollamaApiUrl = if ($env:OLLAMA_BASE_URL) { $env:OLLAMA_BASE_URL } else { "http://127.0.0.1:11434" }

function Write-Step {
	param([string]$Message)
	Write-Host ""
	Write-Host "== $Message" -ForegroundColor Cyan
}

function Find-Python {
	$py = Get-Command py -ErrorAction SilentlyContinue
	if ($py) {
		return @("py", "-3")
	}

	$python = Get-Command python -ErrorAction SilentlyContinue
	if ($python) {
		return @("python")
	}

	throw "Python 3 was not found. Install Python 3.11 or newer from https://www.python.org/downloads/windows/ and select 'Add python.exe to PATH'."
}

function Test-OllamaApi {
	try {
		Invoke-RestMethod -Method GET -Uri "$ollamaApiUrl/api/tags" -TimeoutSec 5 | Out-Null
		return $true
	}
	catch {
		return $false
	}
}

function Write-OllamaNetworkInstructions {
	Write-Warning "Ollama API is not responding at $ollamaApiUrl."
	Write-Host "Start Ollama manually and make sure its API is reachable from this computer."
	Write-Host "If Windows asks for network access, allow access on private networks."
}

Write-Host "PDF Knowledge Assistant setup"
Write-Host "Project: $projectRoot"

Write-Step "Preparing folders"
if (-not (Test-Path $docsPath)) {
	New-Item -ItemType Directory -Path $docsPath | Out-Null
	Write-Host "Created PDF folder: $docsPath"
}
else {
	Write-Host "PDF folder found: $docsPath"
}

Write-Step "Checking Python"
$pythonCommand = @(Find-Python)
$pythonLauncher = $pythonCommand[0]
$pythonLauncherArgs = @()
if ($pythonCommand.Length -gt 1) {
	$pythonLauncherArgs = $pythonCommand[1..($pythonCommand.Length - 1)]
}
Write-Host "Python command: $($pythonCommand -join ' ')"

Write-Step "Creating local Python environment"
if (-not (Test-Path $pythonExe)) {
	& $pythonLauncher @pythonLauncherArgs -m venv $venvPath
}
else {
	Write-Host "Existing virtual environment found: $venvPath"
}

Write-Step "Installing Python packages"
& $pythonExe -m pip install --upgrade pip
& $pipExe install -r (Join-Path $projectRoot "requirements.txt")

Write-Step "Checking Ollama"
$ollama = Get-Command ollama -ErrorAction SilentlyContinue
if (-not $ollama) {
	Write-Warning "Ollama is not installed or is not on PATH."
	Write-Host "Install Ollama from https://ollama.com/download/windows, then run this script again."
	Write-Host "The Python environment is ready, but model download was skipped."
	exit 0
}

if (-not (Test-OllamaApi)) {
	Write-OllamaNetworkInstructions
	Write-Host "Then run this script again. The Python environment is already prepared."
	exit 0
}

if (-not $SkipModelDownload) {
	Write-Step "Downloading Ollama models"
	Write-Host "This can take a while the first time."
	& ollama pull $chatModel
	& ollama pull $embedModel
}
else {
	Write-Host "Skipping model download because -SkipModelDownload was used."
}

Write-Step "Setup complete"
Write-Host "Run the API with:"
Write-Host "  .\Run.ps1"
