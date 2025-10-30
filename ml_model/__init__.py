"""ml_model package exports.

Add new production wrapper `YOLOV8Model` for detection/tracking/counting.
"""
from .yolo_model import YOLOModel
try:
	from .yolov8_model import YOLOV8Model  # optional production wrapper
except Exception:
	YOLOV8Model = None

__all__ = ["YOLOModel", "YOLOV8Model"]
