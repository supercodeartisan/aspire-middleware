# Run Django admin UI locally
# Prerequisites: Docker (for db + redis), Python 3.10+, pip

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host ">>> Starting PostgreSQL and Redis (Docker)..." -ForegroundColor Cyan
docker-compose up -d db redis

Write-Host ">>> Waiting for PostgreSQL to be ready..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

Write-Host ">>> Running migrations..." -ForegroundColor Cyan
python manage.py migrate

Write-Host ">>> Creating superuser (admin / password) if not exists..." -ForegroundColor Cyan
python manage.py createsuperuser --no-input 2>$null; if ($LASTEXITCODE -ne 0) { Write-Host "Superuser may already exist. Continue." }

Write-Host ">>> Collecting static files (admin UI)..." -ForegroundColor Cyan
python manage.py collectstatic --no-input

Write-Host ">>> Starting server (local + LAN)..." -ForegroundColor Green
Write-Host ">>> On this machine:  http://127.0.0.1:8000  or  http://localhost:8000" -ForegroundColor Green
Write-Host ">>> On other devices (same Wi‑Fi):  http://YOUR_IP:8000  (e.g. http://192.168.1.100:8000)" -ForegroundColor Cyan
Write-Host ">>> Django Admin:  /django/admin/   Login: admin / password" -ForegroundColor Yellow
uvicorn website.asgi:app --reload --host 0.0.0.0 --port 8000
