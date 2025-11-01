# GPU Virtual Environment Setup Guide

## System Information
- **GPU**: NVIDIA GeForce RTX 3070 Ti Laptop GPU (8GB)
- **CUDA Version**: 13.0 (Driver: 580.88)
- **PyTorch CUDA**: 11.8 (compatible with CUDA 13.0)

## Setup Complete! ✓

Your GPU virtual environment (`venv-gpu`) has been successfully configured with all necessary dependencies for GPU-accelerated YOLO inference.

## What Was Installed

### Core ML Frameworks
- **PyTorch 2.7.1+cu118** - Deep learning framework with CUDA 11.8 support
- **torchvision 0.22.1+cu118** - Computer vision utilities
- **torchaudio 2.7.1+cu118** - Audio processing utilities

### YOLOv8 & Computer Vision
- **ultralytics 8.3.223** - YOLOv8 implementation
- **opencv-python 4.12.0.88** - Computer vision library
- **opencv-python-headless 4.12.0.88** - Headless version for servers
- **onnxruntime-gpu 1.23.2** - GPU-accelerated ONNX runtime

### Django & API
- **Django 5.2.7** - Web framework
- **djangorestframework 3.16.1** - REST API framework
- **channels 4.3.1** - WebSocket support
- **channels-redis 4.3.0** - Redis channel layer

### Background Processing
- **celery 5.5.3** - Distributed task queue
- **redis 5.2.1** - In-memory data store

### Video Processing
- **moviepy 2.2.1** - Video editing library
- **imageio 2.37.0** - Image I/O library
- **imageio_ffmpeg 0.6.0** - FFmpeg bindings

### Monitoring & Utilities
- **pynvml 13.0.1** - NVIDIA GPU monitoring
- **psutil 7.1.2** - System monitoring
- **numpy 2.2.6** - Numerical computing
- **scipy 1.16.3** - Scientific computing
- **matplotlib 3.10.7** - Plotting library

## Verification Results

### ✓ GPU Detection
```
GPU Name: NVIDIA GeForce RTX 3070 Ti Laptop GPU
Total Memory: 8.00 GB
CUDA Available: Yes
CUDA Version: 11.8
```

### ✓ PyTorch GPU Test
```
Successfully created and computed tensors on GPU
Device: cuda:0
```

### ✓ YOLOv8 Model
```
Ultralytics imported successfully
Model file 'yolov8n.pt' found
```

## How to Use

### 1. Activate the Environment (Always Do This First!)

```powershell
# In PowerShell
.\venv-gpu\Scripts\Activate.ps1

# You should see (venv-gpu) in your prompt
```

### 2. Run the Application

```powershell
# Start Redis (required for Celery)
# Use Docker or install Redis separately

# Run migrations
python manage.py migrate

# Start Django development server
python manage.py runserver

# In another terminal (with venv-gpu activated):
# Start Celery worker
celery -A tm_project worker --loglevel=info
```

### 3. Test GPU Acceleration

```powershell
# Run the GPU test script anytime
python test_gpu.py
```

## Environment Activation Quick Reference

```powershell
# Activate
.\venv-gpu\Scripts\Activate.ps1

# Deactivate
deactivate

# Check if activated (should show venv-gpu path)
where python
```

## Important Notes

1. **Always activate the environment** before running any commands
2. The environment is configured for **GPU inference** - YOLO will automatically use your RTX 3070 Ti
3. **Redis must be running** for Celery background tasks to work
4. Your CUDA 13.0 drivers are **compatible** with PyTorch CUDA 11.8 build

## Next Steps

1. **Configure Redis**: Make sure Redis is installed and running
2. **Update Settings**: Check `tm_project/settings.py` for GPU-specific configurations
3. **Replace Stub Model**: Update `processor/ml/yolo_stub.py` with real YOLOv8 implementation
4. **Test Video Processing**: Upload a test video to verify GPU acceleration

## Troubleshooting

### GPU Not Detected
```powershell
# Check NVIDIA driver
nvidia-smi

# Verify PyTorch CUDA
python -c "import torch; print(torch.cuda.is_available())"
```

### Environment Issues
```powershell
# Recreate environment if needed
deactivate
Remove-Item -Recurse -Force venv-gpu
python -m venv venv-gpu
.\venv-gpu\Scripts\Activate.ps1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements-gpu.txt
```

### Memory Issues
- Your RTX 3070 Ti has 8GB VRAM
- For large batch processing, consider reducing batch size
- Monitor GPU memory with `nvidia-smi` or `python test_gpu.py`

## Performance Tips

1. **Batch Processing**: Process multiple frames/videos together when possible
2. **Model Optimization**: Consider using TensorRT for faster inference
3. **Mixed Precision**: Use FP16 for faster processing (if model supports it)
4. **Monitor GPU**: Keep an eye on `nvidia-smi` for utilization and temperature

---

**Setup completed on**: November 1, 2025  
**Python Version**: 3.13  
**Virtual Environment**: `venv-gpu`
