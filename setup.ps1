# ============================================
# TrafficManagementPy Setup Script
# ============================================

Write-Host "============================================" -ForegroundColor Cyan
Write-Host " TrafficManagementPy Setup Script" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "[1/5] Activating virtual environment..." -ForegroundColor Yellow
& .\venv-gpu\Scripts\Activate.ps1

Write-Host ""
Write-Host "[2/5] Installing additional requirements..." -ForegroundColor Yellow
pip install python-dotenv supabase

Write-Host ""
Write-Host "[3/5] Running database migrations..." -ForegroundColor Yellow
python manage.py makemigrations processor
python manage.py migrate

Write-Host ""
Write-Host "[4/5] Setting up Raipur traffic data..." -ForegroundColor Yellow
python manage.py setup_raipur_data_fallback

Write-Host ""
Write-Host "[5/5] Setup complete!" -ForegroundColor Green

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host " Ready to start services:" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Terminal 1 (Redis):" -ForegroundColor White
Write-Host "  docker start redis-traffic" -ForegroundColor Gray
Write-Host ""
Write-Host "Terminal 2 (Daphne - Main Server):" -ForegroundColor White
Write-Host "  .\venv-gpu\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "  daphne -b 127.0.0.1 -p 8000 tm_project.asgi:application" -ForegroundColor Gray
Write-Host ""
Write-Host "Terminal 3 (Celery - Background Tasks):" -ForegroundColor White
Write-Host "  .\venv-gpu\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "  celery -A tm_project worker --loglevel=info --pool=threads --concurrency=4" -ForegroundColor Gray
Write-Host ""
Write-Host "Then visit:" -ForegroundColor Green
Write-Host "  🏠 Landing Page:    http://127.0.0.1:8000/" -ForegroundColor Green
Write-Host "  📹 Video Dashboard: http://127.0.0.1:8000/dashboard/" -ForegroundColor Green
Write-Host "  🗺️ Interactive Map: http://127.0.0.1:8000/map/" -ForegroundColor Green
Write-Host "  📊 Analytics:       http://127.0.0.1:8000/analytics/" -ForegroundColor Green
Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan

Read-Host "Press Enter to continue"