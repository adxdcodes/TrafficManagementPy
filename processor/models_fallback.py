"""
Fallback models that work with regular Django (no GIS)
These models use regular fields instead of geometry fields
"""
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Zone(models.Model):
    """Traffic management zones in Raipur (no GIS version)"""
    CONGESTION_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'), 
        ('high', 'High'),
    ]
    
    name = models.CharField(max_length=200)
    # Store bounds as JSON instead of PolygonField
    bounds_json = models.JSONField(
        null=True, blank=True,
        help_text="Zone boundary as GeoJSON polygon"
    )
    congestion_level = models.CharField(max_length=10, choices=CONGESTION_CHOICES, default='low')
    avg_speed = models.FloatField(default=0.0, help_text="Average speed in km/h")
    vehicle_density = models.FloatField(default=0.0, help_text="Vehicles per square kilometer")
    stats_json = models.JSONField(null=True, blank=True, help_text="Additional statistics")
    last_updated = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class TrafficSignal(models.Model):
    """Traffic signals/intersections in Raipur (no GIS version)"""
    STATE_CHOICES = [
        ('red', 'Red'),
        ('yellow', 'Yellow'),
        ('green', 'Green'),
        ('unknown', 'Unknown'),
    ]
    
    CONGESTION_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    
    name = models.CharField(max_length=200)
    # Store location as lat/lng instead of PointField
    latitude = models.FloatField(help_text="Signal latitude")
    longitude = models.FloatField(help_text="Signal longitude")
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name='signals')
    current_state = models.CharField(max_length=10, choices=STATE_CHOICES, default='unknown')
    vehicle_count = models.IntegerField(default=0, help_text="Current vehicles detected")
    congestion_level = models.CharField(max_length=10, choices=CONGESTION_CHOICES, default='low')
    
    # Signal timing (in seconds)
    signal_timing_ns = models.IntegerField(default=30, help_text="North-South green duration")
    signal_timing_ew = models.IntegerField(default=30, help_text="East-West green duration")
    yellow_duration = models.IntegerField(default=3)
    all_red_duration = models.IntegerField(default=2)
    
    # Adaptive control
    is_adaptive = models.BooleanField(default=True, help_text="Use adaptive timing based on traffic")
    is_active = models.BooleanField(default=True, help_text="Signal is operational")
    
    # Location/address
    location = models.CharField(max_length=500, blank=True, help_text="Full address or landmark")
    
    # Camera/processing info
    camera_url = models.CharField(max_length=1000, blank=True, help_text="Associated camera feed URL")
    associated_video_job = models.ForeignKey(
        'processor.VideoJob', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        help_text="Current processing job"
    )
    
    updated_at = models.DateTimeField(auto_now=True, help_text="Last modification time")
    last_updated = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.name
    
    @property
    def total_cycle_time(self):
        """Calculate total signal cycle time"""
        return (self.signal_timing_ns + self.signal_timing_ew + 
                2 * self.yellow_duration + 2 * self.all_red_duration)
    
    @property
    def location_json(self):
        """Return location as GeoJSON point for frontend"""
        return {
            "type": "Point",
            "coordinates": [self.longitude, self.latitude]
        }
    
    class Meta:
        ordering = ['name']


class TrafficLog(models.Model):
    """Historical traffic data logging"""
    signal = models.ForeignKey(TrafficSignal, on_delete=models.CASCADE, related_name='logs')
    timestamp = models.DateTimeField(default=timezone.now)
    vehicle_count = models.IntegerField()
    congestion_index = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Congestion index from 0.0 (free flow) to 1.0 (gridlock)"
    )
    avg_speed = models.FloatField(default=0.0, help_text="Average speed in km/h")
    signal_state = models.CharField(max_length=10)
    metadata = models.JSONField(null=True, blank=True, help_text="Additional detection data")
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['signal', '-timestamp']),
        ]


class VehicleDetection(models.Model):
    """Individual vehicle detection records"""
    VEHICLE_TYPES = [
        ('car', 'Car'),
        ('truck', 'Truck'),
        ('bus', 'Bus'),
        ('bike', 'Bike'),
        ('pedestrian', 'Pedestrian'),
        ('other', 'Other'),
    ]
    
    signal = models.ForeignKey(TrafficSignal, on_delete=models.CASCADE, related_name='detections')
    timestamp = models.DateTimeField(default=timezone.now)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES)
    confidence = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    # Store bounding box as JSON instead of geometry
    bbox_json = models.JSONField(help_text="Bounding box coordinates [x1, y1, x2, y2]")
    speed_estimate = models.FloatField(null=True, blank=True, help_text="Speed estimate in km/h")
    lane_id = models.CharField(max_length=50, null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['signal', '-timestamp']),
            models.Index(fields=['vehicle_type', '-timestamp']),
        ]


class AdaptiveSignalRule(models.Model):
    """Rules for adaptive signal control"""
    signal = models.ForeignKey(TrafficSignal, on_delete=models.CASCADE, related_name='adaptive_rules')
    name = models.CharField(max_length=200)
    condition_json = models.JSONField(help_text="Condition logic as JSON")
    action_json = models.JSONField(help_text="Action to take as JSON")
    priority = models.IntegerField(default=0, help_text="Higher numbers = higher priority")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-priority', 'name']