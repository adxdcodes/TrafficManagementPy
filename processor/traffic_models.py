from django.contrib.gis.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Zone(models.Model):
    """Traffic management zones in Raipur"""
    CONGESTION_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'), 
        ('high', 'High'),
    ]
    
    name = models.CharField(max_length=200)
    bounds = models.PolygonField(help_text="Zone boundary polygon")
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
    """Traffic signals/intersections in Raipur"""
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
    location = models.PointField(help_text="Signal location (lat/lon)")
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
    is_adaptive = models.BooleanField(default=True)
    
    # Camera/processing info
    camera_url = models.CharField(max_length=1000, blank=True, help_text="Associated camera feed URL")
    associated_video_job = models.ForeignKey(
        'processor.VideoJob', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        help_text="Current processing job"
    )
    
    last_updated = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.name
    
    @property
    def total_cycle_time(self):
        """Calculate total signal cycle time"""
        return (self.signal_timing_ns + self.signal_timing_ew + 
                2 * self.yellow_duration + 2 * self.all_red_duration)
    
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
            models.Index(fields=['timestamp']),
        ]


class VehicleDetection(models.Model):
    """Individual vehicle detections for detailed analysis"""
    VEHICLE_TYPE_CHOICES = [
        ('car', 'Car'),
        ('truck', 'Truck'),
        ('bus', 'Bus'),
        ('motorcycle', 'Motorcycle'),
        ('bicycle', 'Bicycle'),
        ('person', 'Person'),
        ('vehicle', 'Vehicle (Generic)'),
    ]
    
    DIRECTION_CHOICES = [
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West'),
        ('unknown', 'Unknown'),
    ]
    
    signal = models.ForeignKey(TrafficSignal, on_delete=models.CASCADE, related_name='detections')
    detection_time = models.DateTimeField(default=timezone.now)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPE_CHOICES)
    confidence = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Detection confidence score"
    )
    bbox_json = models.JSONField(help_text="Bounding box coordinates {x, y, width, height}")
    direction = models.CharField(max_length=10, choices=DIRECTION_CHOICES, default='unknown')
    processed_by = models.CharField(max_length=50, default='yolo_system')
    
    class Meta:
        ordering = ['-detection_time']
        indexes = [
            models.Index(fields=['signal', '-detection_time']),
            models.Index(fields=['vehicle_type', '-detection_time']),
        ]


class AdaptiveSignalRule(models.Model):
    """Rules for adaptive signal control"""
    RULE_TYPE_CHOICES = [
        ('time_based', 'Time Based'),
        ('volume_based', 'Volume Based'),
        ('queue_based', 'Queue Based'),
        ('mixed', 'Mixed Strategy'),
    ]
    
    signal = models.ForeignKey(TrafficSignal, on_delete=models.CASCADE, related_name='adaptive_rules')
    rule_type = models.CharField(max_length=20, choices=RULE_TYPE_CHOICES, default='volume_based')
    
    # Thresholds
    min_green_time = models.IntegerField(default=15, help_text="Minimum green duration (seconds)")
    max_green_time = models.IntegerField(default=60, help_text="Maximum green duration (seconds)")
    volume_threshold_low = models.IntegerField(default=5, help_text="Low traffic threshold")
    volume_threshold_high = models.IntegerField(default=25, help_text="High traffic threshold")
    
    # Time-based rules
    morning_peak_start = models.TimeField(default='07:00')
    morning_peak_end = models.TimeField(default='09:00')
    evening_peak_start = models.TimeField(default='17:00')
    evening_peak_end = models.TimeField(default='19:00')
    peak_hour_factor = models.FloatField(default=1.3)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.signal.name} - {self.rule_type}"
    
    class Meta:
        ordering = ['signal__name']