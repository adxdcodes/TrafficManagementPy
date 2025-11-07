from django.db import models
from django.utils import timezone
from django.conf import settings
import os

# Import traffic management models
if getattr(settings, 'ENABLE_GIS', False) or os.environ.get('ENABLE_GIS', '0') == '1':
    try:
        from .traffic_models import *
    except ImportError:
        # Fallback if GIS libraries not available
        from .models_fallback import Zone, TrafficSignal, TrafficLog, VehicleDetection, AdaptiveSignalRule
else:
    # Use fallback models by default
    from .models_fallback import Zone, TrafficSignal, TrafficLog, VehicleDetection, AdaptiveSignalRule


class VideoJob(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    uploaded_file = models.FileField(upload_to='uploads/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    progress = models.IntegerField(default=0)
    wants_gpu = models.BooleanField(default=False)
    result_file = models.FileField(upload_to='results/', null=True, blank=True)
    result_json = models.JSONField(null=True, blank=True)
    # optional polygon mask specified as a list of normalized points [{"x":0.1,"y":0.2}, ...]
    mask_json = models.JSONField(null=True, blank=True)
    # whether this job is allowed to fallback to CPU if GPU is requested but unavailable
    allow_cpu_fallback = models.BooleanField(default=True)
    # desired processing FPS (sampling rate) - frontend may set this per job
    target_fps = models.FloatField(default=5.0)
    # frame interval: process every N frames (1 = every frame, 30 = every 30th frame)
    frame_interval = models.IntegerField(default=1)
    # celery task ID for cancellation
    task_id = models.CharField(max_length=255, null=True, blank=True)
    logs = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'Job {self.pk} - {self.status}'


class Camera(models.Model):
    """Represents a camera source that can be assigned to streams.

    For the MVP the camera has a name, a source URL (rtsp/http or a test file path), and an
    `enabled` flag which acts like a permission toggle in the UI.
    """
    name = models.CharField(max_length=200)
    source_url = models.CharField(max_length=1000)
    enabled = models.BooleanField(default=True)

    def __str__(self):
        return self.name
