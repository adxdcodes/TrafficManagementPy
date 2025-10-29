# Traffic Management ML Dashboard (MVP)

This repository contains a small Django-based MVP to upload video streams/files, run a stubbed YOLO model (can be replaced by a real tuned YOLOv8), and return processed video + JSON data. It supports both file uploads and simple WebSocket streaming (binary frames). Processing runs in background tasks via Celery and Redis.

Features included in the scaffold:

- Django + Django REST Framework API endpoints to upload videos and get job status
- Channels (WebSocket) consumer to accept binary frames for live streams
- Celery + Redis wiring to process jobs in background
- A pluggable ML interface and a `yolo_stub` model for development
- Dockerfile + docker-compose for local development

Quick start (PowerShell):

```powershell
# build and start services
docker-compose up --build

# in another shell (or use the web UI) you can POST to http://localhost:8000/api/videos/ with form-data 'file'
```

Notes and next steps:

- Replace `processor/ml/yolo_stub.py` with an actual YOLOv8 wrapper (PyTorch/Ultralytics).
- Improve stream handling: the current consumer writes binary frames to a .bin file. Replace with real containerized ingestion (FFmpeg) or handle chunks properly.
- Add authentication, quotas, and upload scanning for production use.
