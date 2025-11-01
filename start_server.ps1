# Traffic Management System - Startup Script
# This script starts the Daphne server with WebSocket support

Write-Host "🚀 Starting Traffic Management System..." -ForegroundColor Green
Write-Host ""

# Check if venv is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "⚠️  Virtual environment not activated!" -ForegroundColor Yellow
    Write-Host "Please run: .\venv-gpu\Scripts\Activate.ps1" -ForegroundColor Yellow
    exit 1
}

# Check if Redis is running
Write-Host "🔍 Checking Redis..." -ForegroundColor Cyan
$redis = docker ps --filter "name=redis-traffic" --format "{{.Names}}"
if (-not $redis) {
    Write-Host "⚠️  Redis is not running. Starting Redis..." -ForegroundColor Yellow
    docker start redis-traffic 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Starting new Redis container..." -ForegroundColor Yellow
        docker run -d --name redis-traffic -p 6379:6379 redis:alpine
    }
    Start-Sleep -Seconds 2
}
Write-Host "✅ Redis is running" -ForegroundColor Green
Write-Host ""

# Check if Daphne is installed
Write-Host "🔍 Checking Daphne..." -ForegroundColor Cyan
$daphne = pip show daphne 2>$null
if (-not $daphne) {
    Write-Host "⚠️  Daphne not installed. Installing..." -ForegroundColor Yellow
    pip install daphne
}
Write-Host "✅ Daphne is installed" -ForegroundColor Green
Write-Host ""

# Start Daphne server
Write-Host "🌐 Starting Daphne Server on http://127.0.0.1:8000/" -ForegroundColor Green
Write-Host "   (WebSocket support enabled)" -ForegroundColor Gray
Write-Host ""
Write-Host "📝 Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

daphne -b 127.0.0.1 -p 8000 tm_project.asgi:application
