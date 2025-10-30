"""
Simple YOLO model wrapper stub.

This file provides a small pluggable class matching the project's model contract:
- estimate_resources(input_path) -> dict  (estimates CPU/GPU/memory/time)
- process(input_path, output_path, use_gpu=False, progress_cb=None) -> dict

Replace the internals with the real YOLOv8/Ultralytics wrapper when ready.
"""
from typing import Callable, Dict, Optional
import time
import os

class YOLOModel:
    """A minimal stub for a YOLO-like model.

    Methods:
      - estimate_resources(input_path): returns rough estimate
      - process(input_path, output_path, use_gpu=False, progress_cb=None): simulates processing and writes a small placeholder output file
    """

    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path

    def estimate_resources(self, input_path: str) -> Dict[str, float]:
        """Return a small dict with estimated resources.

        The values are heuristic placeholders. A real implementation should
        inspect the model, frame size, and desired processing options.
        """
        # Simple heuristic: larger files take more time/memory
        try:
            size_mb = os.path.getsize(input_path) / (1024 * 1024)
        except Exception:
            size_mb = 10.0
        return {
            "estimated_time_seconds": max(1.0, size_mb * 0.5),
            "estimated_cpu_cores": 1.0 if size_mb < 100 else 2.0,
            "estimated_gpu_memory_mb": 0.0,  # 0 signals CPU-only default in the stub
        }

    def process(self, input_path: str, output_path: str, use_gpu: bool = False, progress_cb: Optional[Callable[[int], None]] = None) -> Dict:
        """Simulate processing of a video/file and produce a small JSON-like result.

        - Writes a small placeholder text file to `output_path` to simulate an output video.
        - Calls progress_cb(percent_int) periodically if provided.
        - Returns a result dict with keys: result_file, detections_summary
        """
        # Simulate a processing loop
        total_steps = 5
        for i in range(1, total_steps + 1):
            time.sleep(0.2)  # short sleep to simulate work
            pct = int(i / total_steps * 100)
            if progress_cb:
                try:
                    progress_cb(pct)
                except Exception:
                    pass

        # ensure output directory exists
        out_dir = os.path.dirname(output_path)
        if out_dir and not os.path.exists(out_dir):
            os.makedirs(out_dir, exist_ok=True)

        # create a tiny placeholder file to represent processed output
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('STUB PROCESSED OUTPUT for: ' + os.path.basename(input_path) + '\n')
            f.write('use_gpu=' + str(bool(use_gpu)) + '\n')

        # return a simple JSON-like summary
        result = {
            'result_file': output_path,
            'detections_summary': {
                'vehicles': 0,
                'persons': 0,
            },
            'model': 'yolo-stub',
            'used_gpu': bool(use_gpu),
        }
        return result
