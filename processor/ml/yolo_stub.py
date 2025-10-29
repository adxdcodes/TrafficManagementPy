import time
import shutil
import os
from .base import ModelInterface


class YOLOStub(ModelInterface):
    def __init__(self, use_gpu: bool = False):
        self.use_gpu = use_gpu

    def estimate_resources(self, video_path: str) -> dict:
        # naive estimate based on file size
        size_mb = os.path.getsize(video_path) / (1024 * 1024)
        est_time = int(size_mb * 0.5)
        return {
            'gpu': self.use_gpu,
            'gpus': 1 if self.use_gpu else 0,
            'memory_gb': 4 if not self.use_gpu else 8,
            'cpu_cores': 2,
            'est_time_sec': est_time,
        }

    def process(self, video_path: str, output_path: str, on_progress=None) -> dict:
        # simple stub: copy input to output while reporting progress
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        total_steps = 5
        for i in range(total_steps):
            time.sleep(0.5)
            if on_progress:
                on_progress((i + 1) / total_steps)

        shutil.copy(video_path, output_path)
        metadata = {
            'objects': [],
            'processed_with': 'yolo_stub',
            'use_gpu': self.use_gpu,
        }
        return {'output_video': output_path, 'metadata': metadata, 'logs': 'stub processed'}
