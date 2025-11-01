import torch
import sys

print("=" * 60)
print("GPU Setup Verification")
print("=" * 60)

# PyTorch version
print(f"\nPyTorch version: {torch.__version__}")

# CUDA availability
cuda_available = torch.cuda.is_available()
print(f"CUDA available: {cuda_available}")

if cuda_available:
    print(f"CUDA version: {torch.version.cuda}")
    print(f"Number of GPUs: {torch.cuda.device_count()}")
    print(f"Current GPU: {torch.cuda.current_device()}")
    print(f"GPU Name: {torch.cuda.get_device_name(0)}")
    
    # Test GPU memory
    print(f"\nGPU Memory:")
    print(f"  Total: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
    print(f"  Allocated: {torch.cuda.memory_allocated(0) / 1024**3:.2f} GB")
    print(f"  Reserved: {torch.cuda.memory_reserved(0) / 1024**3:.2f} GB")
    
    # Test a simple tensor operation on GPU
    print(f"\n✓ Testing GPU computation...")
    x = torch.rand(5, 3).cuda()
    y = torch.rand(5, 3).cuda()
    z = x + y
    print(f"  Successfully created and computed tensors on GPU!")
    print(f"  Result device: {z.device}")
else:
    print("\n⚠ WARNING: CUDA is not available!")
    print("  Please check your GPU drivers and CUDA installation.")

# Test ultralytics (YOLO)
print(f"\n{'=' * 60}")
print("Testing Ultralytics (YOLOv8)")
print("=" * 60)
try:
    from ultralytics import YOLO
    print("✓ Ultralytics imported successfully")
    
    # Check if model file exists
    import os
    model_path = "yolov8n.pt"
    if os.path.exists(model_path):
        print(f"✓ Model file '{model_path}' found")
    else:
        print(f"⚠ Model file '{model_path}' not found (will be downloaded on first use)")
except Exception as e:
    print(f"✗ Error importing ultralytics: {e}")

# Test pynvml
print(f"\n{'=' * 60}")
print("Testing NVIDIA Management Library (pynvml)")
print("=" * 60)
try:
    import pynvml
    pynvml.nvmlInit()
    driver_version = pynvml.nvmlSystemGetDriverVersion()
    print(f"✓ NVIDIA Driver version: {driver_version}")
    
    handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    gpu_name = pynvml.nvmlDeviceGetName(handle)
    memory_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
    
    print(f"✓ GPU: {gpu_name}")
    print(f"  Memory Total: {memory_info.total / 1024**3:.2f} GB")
    print(f"  Memory Free: {memory_info.free / 1024**3:.2f} GB")
    print(f"  Memory Used: {memory_info.used / 1024**3:.2f} GB")
    
    pynvml.nvmlShutdown()
except Exception as e:
    print(f"✗ Error with pynvml: {e}")

print(f"\n{'=' * 60}")
print("Setup verification complete!")
print("=" * 60)
