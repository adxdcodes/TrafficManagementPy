# 🚀 Traffic Management System - Startup Guide

## The Issue with Django's `runserver`

Django's built-in development server (`python manage.py runserver`) **does NOT support WebSockets**. This is why you're getting the WebSocket connection error:

```
WebSocket connection to 'ws://localhost:8000/ws/jobs/1/' failed
```

## ✅ Solution: Use Daphne

**Daphne** is an ASGI server (like WSGI but with WebSocket support) that's built for Django Channels.

## 🔧 How to Run the Application

### Method 1: Using Daphne (RECOMMENDED for WebSockets)

#### Step 1: Stop Django's runserver
If you have `python manage.py runserver` running, **stop it** (Ctrl+C).

#### Step 2: Start Daphne
```powershell
# Activate venv
.\venv-gpu\Scripts\Activate.ps1

# Run with Daphne
daphne -b 0.0.0.0 -p 8000 tm_project.asgi:application
```

#### Alternative: Bind to localhost only
```powershell
daphne -b 127.0.0.1 -p 8000 tm_project.asgi:application
```

### Method 2: Create a Startup Script (EASIEST)

I've created a startup script for you. Just run:

```powershell
.\venv-gpu\Scripts\Activate.ps1
.\start_server.ps1
```

## 📋 Complete Startup Sequence

### Terminal 1: Redis
```powershell
# Make sure Redis is running
docker start redis-traffic

# OR if not started yet
docker run -d --name redis-traffic -p 6379:6379 redis:alpine
```

### Terminal 2: Daphne Server
```powershell
.\venv-gpu\Scripts\Activate.ps1
daphne -b 127.0.0.1 -p 8000 tm_project.asgi:application
```

### Terminal 3: Celery Worker
```powershell
.\venv-gpu\Scripts\Activate.ps1
celery -A tm_project worker --loglevel=info --pool=solo
```

## 🎯 What to Expect

### With Daphne (Correct Setup)
```
✅ HTTP requests work (pages load)
✅ WebSocket connections work (real-time updates)
✅ Video uploads process correctly
✅ Live preview updates appear
✅ Progress bars update in real-time
```

### With runserver (Old Setup - Won't Work)
```
✅ HTTP requests work (pages load)
❌ WebSocket connections FAIL
❌ No real-time updates
❌ Progress stuck at 0%
```

## 🐛 Troubleshooting

### Error: "daphne: command not found"
```powershell
# Make sure venv is activated
.\venv-gpu\Scripts\Activate.ps1

# Install daphne
pip install daphne
```

### Error: "Address already in use"
Something is already running on port 8000.

```powershell
# Find what's using port 8000
Get-NetTCPConnection -LocalPort 8000

# Kill the process (replace PID)
Stop-Process -Id <PID>

# Or use a different port
daphne -p 8001 tm_project.asgi:application
```

### WebSockets still not working
1. **Check Redis is running**: `docker ps | Select-String redis`
2. **Check Daphne logs** for errors
3. **Clear browser cache** and refresh
4. **Check browser console** for detailed error messages

### Static files not loading
Daphne doesn't serve static files in production mode. For development:

```powershell
# In settings.py, make sure DEBUG = True
# Daphne will serve static files automatically
```

## 📊 Comparison

| Feature | runserver | Daphne |
|---------|-----------|--------|
| HTTP/HTTPS | ✅ | ✅ |
| WebSockets | ❌ | ✅ |
| Static Files (DEBUG=True) | ✅ | ✅ |
| Production Ready | ❌ | ✅ |
| Auto-reload on code change | ✅ | ❌ |

## 💡 Pro Tips

### Auto-reload with Daphne (Development)
For auto-reload during development, use `watchdog`:

```powershell
pip install watchdog
watchmedo auto-restart --directory=./ --pattern=*.py --recursive -- daphne -b 127.0.0.1 -p 8000 tm_project.asgi:application
```

### Running in Background
```powershell
# Start in background (PowerShell)
Start-Process -NoNewWindow daphne -ArgumentList "-b","127.0.0.1","-p","8000","tm_project.asgi:application"
```

### Check if Daphne is Running
```powershell
Get-Process daphne
```

### Stop Daphne
```powershell
# Find the process
Get-Process daphne

# Stop it (replace with actual PID)
Stop-Process -Name daphne
```

## 🔧 Advanced Configuration

### Custom Daphne Settings

Create a `daphne_config.py`:
```python
bind = "127.0.0.1:8000"
workers = 4
timeout = 120
```

### Using with Nginx (Production)
```nginx
upstream daphne {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://daphne;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }

    location /ws/ {
        proxy_pass http://daphne;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## 📝 Quick Reference

### Start Everything
```powershell
# Terminal 1: Redis
docker start redis-traffic

# Terminal 2: Daphne
.\venv-gpu\Scripts\Activate.ps1
daphne -b 127.0.0.1 -p 8000 tm_project.asgi:application

# Terminal 3: Celery
.\venv-gpu\Scripts\Activate.ps1
celery -A tm_project worker --loglevel=info --pool=solo
```

### Stop Everything
```powershell
# Stop Daphne (Ctrl+C in Terminal 2)
# Stop Celery (Ctrl+C in Terminal 3)
# Stop Redis
docker stop redis-traffic
```

### Check Status
```powershell
# Redis
docker ps | Select-String redis

# Daphne (should see process)
Get-Process daphne

# Celery (check terminal output)
```

## ✅ Success Checklist

After starting with Daphne:
- [ ] Redis container is running
- [ ] Daphne server started without errors
- [ ] Celery worker is running
- [ ] Open http://127.0.0.1:8000/
- [ ] Dashboard loads correctly
- [ ] Upload a test video
- [ ] WebSocket connects (check browser console)
- [ ] Progress updates in real-time
- [ ] Video processing completes

## 🎉 You're All Set!

Once you start with Daphne:
1. **WebSockets will work** ✅
2. **Real-time updates will appear** ✅
3. **Progress bars will update** ✅
4. **Live preview frames will show** ✅

---

**Created**: November 1, 2025  
**Status**: Required for WebSocket functionality  
**Alternative**: Use Django Channels + Daphne (not runserver)
