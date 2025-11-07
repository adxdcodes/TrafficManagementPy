@echo off
echo ============================================
echo  TrafficManagementPy Startup Script
echo ============================================

echo.
echo [1/5] Activating virtual environment...
call .\venv-gpu\Scripts\Activate.ps1

echo.
echo [2/5] Installing additional requirements...
pip install python-dotenv supabase

echo.
echo [3/5] Running database migrations...
python manage.py makemigrations processor
python manage.py migrate

echo.
echo [4/5] Setting up Raipur traffic data...
python manage.py setup_raipur_data

echo.
echo [5/5] Setup complete!
echo.
echo ============================================
echo  Ready to start services:
echo ============================================
echo  Terminal 1: docker start redis-traffic
echo  Terminal 2: daphne -b 127.0.0.1 -p 8000 tm_project.asgi:application
echo  Terminal 3: celery -A tm_project worker --loglevel=info --pool=threads --concurrency=4
echo.
echo  Then visit: http://127.0.0.1:8000/
echo ============================================

pause