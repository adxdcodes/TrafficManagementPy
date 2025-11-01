# Traffic Management System - Complete Startup Script
# This script starts all required services

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "  🚦 Traffic Management System - Startup  " -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

# Check if venv is activated
if (-not $env:VIRTUAL_ENV) {
    Write-Host "❌ Virtual environment not activated!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please run:" -ForegroundColor Yellow
    Write-Host "  .\venv-gpu\Scripts\Activate.ps1" -ForegroundColor White
    Write-Host "  .\start_all.ps1" -ForegroundColor White
    Write-Host ""
    exit 1
}

Write-Host "✅ Virtual environment: $env:VIRTUAL_ENV" -ForegroundColor Green
Write-Host ""

# Function to check if port is in use
function Test-Port {
    param([int]$Port)
    $connection = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
    return $null -ne $connection
}

# 1. Check and start Redis
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📦 Service 1/3: Redis" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

$redis = docker ps --filter "name=redis-traffic" --format "{{.Names}}" 2>$null
if (-not $redis) {
    Write-Host "⚠️  Redis not running. Starting..." -ForegroundColor Yellow
    docker start redis-traffic 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "   Creating new Redis container..." -ForegroundColor Yellow
        docker run -d --name redis-traffic -p 6379:6379 redis:alpine | Out-Null
    }
    Start-Sleep -Seconds 3
}

$redis = docker ps --filter "name=redis-traffic" --format "{{.Status}}"
if ($redis) {
    Write-Host "✅ Redis is running on port 6379" -ForegroundColor Green
    Write-Host "   Status: $redis" -ForegroundColor Gray
} else {
    Write-Host "❌ Failed to start Redis!" -ForegroundColor Red
    exit 1
}
Write-Host ""

# 2. Start Daphne Server
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "🌐 Service 2/3: Daphne Web Server" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

if (Test-Port -Port 8000) {
    Write-Host "⚠️  Port 8000 already in use!" -ForegroundColor Yellow
    $existing = Get-NetTCPConnection -LocalPort 8000 | Select-Object -First 1
    if ($existing) {
        $process = Get-Process -Id $existing.OwningProcess -ErrorAction SilentlyContinue
        if ($process) {
            Write-Host "   Process: $($process.ProcessName) (PID: $($process.Id))" -ForegroundColor Gray
            Write-Host ""
            $response = Read-Host "   Kill this process? (y/n)"
            if ($response -eq 'y') {
                Stop-Process -Id $process.Id -Force
                Start-Sleep -Seconds 2
            } else {
                Write-Host "   Please stop the existing server manually and try again." -ForegroundColor Yellow
                exit 1
            }
        }
    }
}

Write-Host "🚀 Starting Daphne on http://127.0.0.1:8000/" -ForegroundColor Green
Write-Host "   WebSocket support: Enabled" -ForegroundColor Gray
Write-Host "   Auto-reload: Disabled (restart manually after code changes)" -ForegroundColor Gray
Write-Host ""

# Start Daphne in background
Start-Job -Name "Daphne" -ScriptBlock {
    Set-Location $using:PWD
    & "$using:env:VIRTUAL_ENV\Scripts\daphne.exe" -b 127.0.0.1 -p 8000 tm_project.asgi:application
} | Out-Null

Start-Sleep -Seconds 3

if (Test-Port -Port 8000) {
    Write-Host "✅ Daphne server is running" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to start Daphne!" -ForegroundColor Red
    Write-Host "   Check for errors with: Get-Job | Receive-Job" -ForegroundColor Yellow
    exit 1
}
Write-Host ""

# 3. Start Celery Worker
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "⚙️  Service 3/3: Celery Worker" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

Write-Host "🚀 Starting Celery worker..." -ForegroundColor Green
Write-Host "   Concurrency: 16 (solo pool for Windows)" -ForegroundColor Gray
Write-Host "   GPU support: Enabled" -ForegroundColor Gray
Write-Host ""

# Start Celery in background
Start-Job -Name "Celery" -ScriptBlock {
    Set-Location $using:PWD
    & "$using:env:VIRTUAL_ENV\Scripts\celery.exe" -A tm_project worker --loglevel=info --pool=solo
} | Out-Null

Start-Sleep -Seconds 5

$celeryJob = Get-Job -Name "Celery" -ErrorAction SilentlyContinue
if ($celeryJob -and $celeryJob.State -eq "Running") {
    Write-Host "✅ Celery worker is running" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to start Celery!" -ForegroundColor Red
    Write-Host "   Check for errors with: Get-Job -Name Celery | Receive-Job" -ForegroundColor Yellow
    exit 1
}
Write-Host ""

# Summary
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host "  ✅ ALL SERVICES RUNNING  " -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Dashboard:  http://127.0.0.1:8000/" -ForegroundColor White
Write-Host "📊 Old UI:     http://127.0.0.1:8000/old/" -ForegroundColor Gray
Write-Host "🔧 Admin:      http://127.0.0.1:8000/admin/" -ForegroundColor Gray
Write-Host ""
Write-Host "📝 Service Status:" -ForegroundColor Cyan
Write-Host "   Redis:   ✅ Running on port 6379" -ForegroundColor White
Write-Host "   Daphne:  ✅ Running on port 8000 (WebSockets enabled)" -ForegroundColor White
Write-Host "   Celery:  ✅ Running (GPU-enabled worker)" -ForegroundColor White
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "📋 Commands:" -ForegroundColor Cyan
Write-Host "   View logs:     Get-Job | Receive-Job" -ForegroundColor White
Write-Host "   Stop all:      Get-Job | Stop-Job; Get-Job | Remove-Job" -ForegroundColor White
Write-Host "   Check status:  Get-Job" -ForegroundColor White
Write-Host ""
Write-Host "⚠️  Note: Services are running in background jobs" -ForegroundColor Yellow
Write-Host "   Close this window or run stop command to shut down" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to view live logs (Ctrl+C to stop monitoring)..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
Write-Host ""

# Monitor logs
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "  📊 Live Service Logs  " -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop monitoring (services will keep running)" -ForegroundColor Yellow
Write-Host ""

try {
    while ($true) {
        Get-Job | Receive-Job
        Start-Sleep -Seconds 2
    }
} finally {
    Write-Host ""
    Write-Host "📊 Log monitoring stopped. Services are still running." -ForegroundColor Green
    Write-Host ""
    Write-Host "To stop all services:" -ForegroundColor Yellow
    Write-Host "  Get-Job | Stop-Job; Get-Job | Remove-Job; docker stop redis-traffic" -ForegroundColor White
    Write-Host ""
}
