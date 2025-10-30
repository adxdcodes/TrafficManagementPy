# ml_model

This folder contains pluggable model wrappers used by the TrafficManagement project.

Currently it includes a small stub implementation `YOLOModel` in `yolo_model.py`.

Model contract (minimal):

- estimate_resources(input_path: str) -> dict

  - Should return estimates for processing time, CPU cores, and GPU memory when applicable.

- process(input_path: str, output_path: str, use_gpu: bool = False, progress_cb: Optional[callable] = None) -> dict
  - Should run inference over the provided input and produce an output file (video or annotated frames) and a JSON-like summary of detections.
  - Should call progress_cb(percent_int) periodically if provided.

Replace `yolo_model.py` contents with a real wrapper for Ultralytics/YOLOv8 or your preferred detection model when ready.
