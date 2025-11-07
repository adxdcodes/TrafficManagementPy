from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.generic import TemplateView
from django.contrib.gis.geos import Point, Polygon
from django.contrib.gis.measure import D
from django.db import models
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from rest_framework import serializers
from .traffic_models import Zone, TrafficSignal, TrafficLog, VehicleDetection
from .models import VideoJob
import json
from datetime import datetime, timedelta
from django.utils import timezone


# Serializers for API responses
class ZoneSerializer(GeoFeatureModelSerializer):
    class Meta:
        model = Zone
        geo_field = 'bounds'
        fields = ['id', 'name', 'congestion_level', 'avg_speed', 'vehicle_density', 'last_updated']


class TrafficSignalSerializer(GeoFeatureModelSerializer):
    zone_name = serializers.CharField(source='zone.name', read_only=True)
    
    class Meta:
        model = TrafficSignal
        geo_field = 'location'
        fields = ['id', 'name', 'current_state', 'vehicle_count', 'congestion_level', 
                 'signal_timing_ns', 'signal_timing_ew', 'zone_name', 'last_updated']


# Template Views
class RaipurMapView(TemplateView):
    """Interactive map view for Raipur traffic management"""
    template_name = 'traffic/raipur_map_simple.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Raipur Traffic Map'
        context['map_center'] = [21.2514, 81.6091]  # Raipur coordinates
        context['map_zoom'] = 12
        context['raipur_coords'] = {
            'lat': 21.2514,
            'lng': 81.6091,
            'zoom': 12
        }
        return context


class TrafficAnalyticsView(TemplateView):
    """Traffic analytics dashboard"""
    template_name = 'traffic/analytics.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Traffic Analytics'
        
        # Get summary statistics
        context['total_signals'] = TrafficSignal.objects.count()
        context['active_zones'] = Zone.objects.count()
        
        # Get recent activity
        recent_logs = TrafficLog.objects.select_related('signal').order_by('-timestamp')[:10]
        context['recent_activity'] = recent_logs
        
        return context


class ZoneDashboardView(TemplateView):
    """Zone management dashboard"""
    template_name = 'traffic/zone_dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Zone Management'
        context['zones'] = Zone.objects.all().order_by('name')
        return context


class ZoneDetailView(TemplateView):
    """Detailed view for a specific zone"""
    template_name = 'traffic/zone_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        zone_id = kwargs.get('zone_id')
        zone = get_object_or_404(Zone, id=zone_id)
        
        context['zone'] = zone
        context['signals'] = zone.signals.all()
        context['page_title'] = f'{zone.name} - Zone Details'
        
        # Get recent traffic data for this zone
        recent_logs = TrafficLog.objects.filter(
            signal__zone=zone
        ).select_related('signal').order_by('-timestamp')[:20]
        context['recent_logs'] = recent_logs
        
        return context


class SignalDetailView(TemplateView):
    """Detailed view for a specific traffic signal"""
    template_name = 'traffic/signal_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        signal_id = kwargs.get('signal_id')
        signal = get_object_or_404(TrafficSignal, id=signal_id)
        
        context['signal'] = signal
        context['page_title'] = f'{signal.name} - Signal Details'
        
        # Get recent detections and logs
        context['recent_detections'] = signal.detections.order_by('-detection_time')[:50]
        context['recent_logs'] = signal.logs.order_by('-timestamp')[:20]
        
        # Get associated video job if any
        if signal.associated_video_job:
            context['video_job'] = signal.associated_video_job
        
        return context


# API Views
class ZoneListAPI(APIView):
    """API endpoint for zone data"""
    
    def get(self, request):
        zones = Zone.objects.all()
        serializer = ZoneSerializer(zones, many=True)
        return Response(serializer.data)


class TrafficSignalListAPI(APIView):
    """API endpoint for traffic signal data"""
    
    def get(self, request):
        signals = TrafficSignal.objects.select_related('zone').all()
        serializer = TrafficSignalSerializer(signals, many=True)
        return Response(serializer.data)


class SignalUpdateAPI(APIView):
    """API endpoint to update signal data"""
    
    def post(self, request, signal_id):
        signal = get_object_or_404(TrafficSignal, id=signal_id)
        
        # Update signal data from request
        vehicle_count = request.data.get('vehicle_count')
        congestion_level = request.data.get('congestion_level')
        current_state = request.data.get('current_state')
        
        if vehicle_count is not None:
            signal.vehicle_count = vehicle_count
        if congestion_level:
            signal.congestion_level = congestion_level
        if current_state:
            signal.current_state = current_state
            
        signal.last_updated = timezone.now()
        signal.save()
        
        # Create traffic log entry
        TrafficLog.objects.create(
            signal=signal,
            vehicle_count=signal.vehicle_count,
            congestion_index=self.calculate_congestion_index(signal.vehicle_count),
            signal_state=signal.current_state,
            metadata=request.data.get('metadata', {})
        )
        
        serializer = TrafficSignalSerializer(signal)
        return Response(serializer.data)
    
    def calculate_congestion_index(self, vehicle_count):
        """Calculate congestion index (0.0 to 1.0) based on vehicle count"""
        if vehicle_count <= 5:
            return 0.0 + (vehicle_count / 5) * 0.3  # 0.0 to 0.3
        elif vehicle_count <= 15:
            return 0.3 + ((vehicle_count - 5) / 10) * 0.4  # 0.3 to 0.7
        elif vehicle_count <= 30:
            return 0.7 + ((vehicle_count - 15) / 15) * 0.3  # 0.7 to 1.0
        else:
            return 1.0  # Maximum congestion


class TrafficStatsAPI(APIView):
    """API endpoint for traffic statistics"""
    
    def get(self, request):
        # Time range filter
        hours = int(request.GET.get('hours', 24))
        since = timezone.now() - timedelta(hours=hours)
        
        # Aggregate statistics
        stats = {
            'total_signals': TrafficSignal.objects.count(),
            'active_signals': TrafficSignal.objects.exclude(current_state='unknown').count(),
            'high_congestion_signals': TrafficSignal.objects.filter(congestion_level='high').count(),
            'total_zones': Zone.objects.count(),
            'total_detections': VehicleDetection.objects.filter(detection_time__gte=since).count(),
            'avg_vehicles_per_signal': TrafficSignal.objects.aggregate(
                avg=models.Avg('vehicle_count')
            )['avg'] or 0,
        }
        
        # Vehicle type breakdown
        vehicle_types = VehicleDetection.objects.filter(
            detection_time__gte=since
        ).values('vehicle_type').annotate(
            count=models.Count('id')
        ).order_by('-count')
        
        stats['vehicle_type_breakdown'] = list(vehicle_types)
        
        # Congestion levels by zone
        zone_congestion = Zone.objects.values('name', 'congestion_level').order_by('name')
        stats['zone_congestion'] = list(zone_congestion)
        
        return Response(stats)


class RealtimeDataAPI(APIView):
    """API endpoint for real-time dashboard updates"""
    
    def get(self, request):
        # Get latest data for all signals
        signals_data = []
        for signal in TrafficSignal.objects.select_related('zone').all():
            signals_data.append({
                'id': signal.id,
                'name': signal.name,
                'vehicle_count': signal.vehicle_count,
                'congestion_level': signal.congestion_level,
                'current_state': signal.current_state,
                'zone_name': signal.zone.name,
                'last_updated': signal.last_updated.isoformat(),
                'location': [signal.location.y, signal.location.x],
            })
        
        # Get zone summaries
        zones_data = []
        for zone in Zone.objects.all():
            zones_data.append({
                'id': zone.id,
                'name': zone.name,
                'congestion_level': zone.congestion_level,
                'avg_speed': zone.avg_speed,
                'signal_count': zone.signals.count(),
                'last_updated': zone.last_updated.isoformat(),
            })
        
        return Response({
            'signals': signals_data,
            'zones': zones_data,
            'last_updated': timezone.now().isoformat(),
        })


# Integration with existing VideoJob system
def link_video_job_to_signal(video_job_id, signal_id):
    """Link a VideoJob to a traffic signal for processing"""
    try:
        video_job = VideoJob.objects.get(id=video_job_id)
        signal = TrafficSignal.objects.get(id=signal_id)
        
        signal.associated_video_job = video_job
        signal.save()
        
        return True
    except (VideoJob.DoesNotExist, TrafficSignal.DoesNotExist):
        return False


def process_video_results_for_signal(video_job, signal_id=None):
    """Process completed VideoJob results and update traffic data"""
    if not video_job.result_json:
        return
    
    # Find associated signal or use provided signal_id
    if signal_id:
        try:
            signal = TrafficSignal.objects.get(id=signal_id)
        except TrafficSignal.DoesNotExist:
            return
    elif video_job.associated_signal:
        signal = video_job.associated_signal
    else:
        return
    
    # Extract detection data
    detections = video_job.result_json.get('detections', [])
    vehicle_count = len(detections)
    
    # Update signal data
    signal.vehicle_count = vehicle_count
    signal.congestion_level = calculate_congestion_level(vehicle_count)
    signal.last_updated = timezone.now()
    signal.save()
    
    # Create traffic log
    TrafficLog.objects.create(
        signal=signal,
        vehicle_count=vehicle_count,
        congestion_index=calculate_congestion_index(vehicle_count),
        signal_state=signal.current_state,
        metadata={
            'video_job_id': video_job.id,
            'detections_count': len(detections),
            'processing_time': video_job.finished_at - video_job.started_at if video_job.finished_at and video_job.started_at else None,
        }
    )
    
    # Create individual detection records
    for detection in detections[:50]:  # Limit to 50 detections to avoid too much data
        VehicleDetection.objects.create(
            signal=signal,
            vehicle_type=detection.get('class_name', 'vehicle'),
            confidence=detection.get('confidence', 0.0),
            bbox_json=detection.get('bbox', {}),
            direction='unknown',  # Would need additional logic to determine direction
            processed_by=f'video_job_{video_job.id}'
        )


def calculate_congestion_level(vehicle_count):
    """Calculate congestion level based on vehicle count"""
    if vehicle_count > 25:
        return 'high'
    elif vehicle_count > 10:
        return 'medium'
    else:
        return 'low'


def calculate_congestion_index(vehicle_count):
    """Calculate congestion index (0.0 to 1.0) based on vehicle count"""
    if vehicle_count <= 5:
        return 0.0 + (vehicle_count / 5) * 0.3
    elif vehicle_count <= 15:
        return 0.3 + ((vehicle_count - 5) / 10) * 0.4
    elif vehicle_count <= 30:
        return 0.7 + ((vehicle_count - 15) / 15) * 0.3
    else:
        return 1.0