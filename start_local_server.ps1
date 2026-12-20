# One-click starter for Moldova Sovereign AI Tutor API (FastAPI + SymPy + Gemma 4 12B) + Public HTTPS Tunnel
# Run: powershell -ExecutionPolicy Bypass -File .\start_local_server.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "[1/3] Checking Ollama (Vulkan GPU)..." -ForegroundColor Cyan
$ollamaRunning = $false
try {
    $null = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 2
    $ollamaRunning = $true
} catch {}

if (-not $ollamaRunning) {
    $env:OLLAMA_VULKAN = "1"
    $env:OLLAMA_KEEP_ALIVE = "180m"
    $env:OLLAMA_CONTEXT_LENGTH = "8192"
    Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
}

Write-Host "[2/3] Starting Sovereign AI Tutor API (FastAPI) on http://127.0.0.1:8080 ..." -ForegroundColor Cyan
$venvPy = "$PSScriptRoot\.venv\Scripts\python.exe"
Start-Process -FilePath $venvPy -ArgumentList "server.py" -WorkingDirectory $PSScriptRoot -WindowStyle Minimized
Start-Sleep -Seconds 3

$apiKey = (Get-Content "$PSScriptRoot\.api_key" -Raw).Trim()
Write-Host "API Key     : $apiKey" -ForegroundColor Green
Write-Host "Local Docs  : http://127.0.0.1:8080/docs" -ForegroundColor Green

Write-Host "[3/3] Starting Cloudflare Quick Tunnel (copy the https://*.trycloudflare.com URL below)..." -ForegroundColor Cyan
$cf = Get-Command "cloudflared" -ErrorAction SilentlyContinue
if (-not $cf) {
    $cfPath = "C:\Program Files (x86)\cloudflared\cloudflared.exe"
    if (-not (Test-Path $cfPath)) { $cfPath = "C:\Program Files\cloudflared\cloudflared.exe" }
} else {
    $cfPath = $cf.Source
}

& $cfPath tunnel --url http://127.0.0.1:8080
