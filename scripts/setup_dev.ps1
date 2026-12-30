$ErrorActionPreference = "Stop"
Write-Host "=== HealthSight AI Windows PowerShell Setup ===" -ForegroundColor Cyan

if (!(Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example."
}

python scripts/setup_dev.py
Write-Host "Run backend:  python scripts/run_backend.py" -ForegroundColor Green
Write-Host "Run frontend: python scripts/run_frontend.py" -ForegroundColor Green
Write-Host "Run tests:    python scripts/run_tests.py" -ForegroundColor Green
