# Automated 5-Model Sovereign AI Benchmark Tournament (28 cases each)
# Disk-safe: keeps gemma4:e4b & qwen3.5:9b, pulls/tests/cleans heavy 12B-14B models one by one.

$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot

function Test-Model {
    param([string]$ModelName)
    Write-Host "`n============================================================" -ForegroundColor Cyan
    Write-Host "RUNNING BENCHMARK FOR: $ModelName" -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan
    python "$PSScriptRoot\benchmark_suite.py" --model $ModelName
}

# 1. Already installed models
Test-Model "gemma4:e4b"
Test-Model "qwen3.5:9b"

# 2. Candidate heavy models (pull -> test -> rm to keep C: drive safe)
$candidates = @(
    @{ primary = "gemma4:12b"; fallback = "gemma3:12b" },
    @{ primary = "qwen3:14b"; fallback = "qwen3:8b" },
    @{ primary = "ministral-3:14b"; fallback = "ministral-3:8b" }
)

foreach ($c in $candidates) {
    $freeGB = [math]::Round((Get-PSDrive C).Free / 1GB, 2)
    Write-Host "`n[Disk check] Free C: ${freeGB} GB" -ForegroundColor Yellow

    $chosen = $c.primary
    Write-Host "Pulling $chosen ..." -ForegroundColor Green
    ollama pull $chosen
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to pull $chosen, trying fallback $($c.fallback) ..." -ForegroundColor Yellow
        $chosen = $c.fallback
        ollama pull $chosen
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Skipping both $($c.primary) and $($c.fallback)" -ForegroundColor Red
            continue
        }
    }

    Test-Model $chosen

    Write-Host "Cleaning up temporary model $chosen to keep disk free..." -ForegroundColor Yellow
    ollama rm $chosen
}

Write-Host "`n=== TOURNAMENT COMPLETE ===" -ForegroundColor Green
Get-ChildItem "$PSScriptRoot\benchmark_results\*.json" | Select-Object Name, Length, LastWriteTime
