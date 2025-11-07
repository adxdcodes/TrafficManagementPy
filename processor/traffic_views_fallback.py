"""
Fallback traffic views that work without GIS dependencies
"""
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.generic import TemplateView
from django.views import View
from django.db import models
from django.utils import timezone
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
import logging

# Setup logger
logger = logging.getLogger(__name__)

# Check if GIS is enabled
try:
    GIS_ENABLED = getattr(settings, 'ENABLE_GIS', False)
except:
    GIS_ENABLED = False


class AnalyticsAPI(APIView):
    """API for traffic analytics and historical data"""
    
    def get(self, request):
        from django.utils import timezone
        from datetime import timedelta
        import random
        
        period = request.GET.get('period', '24h')
        
        # Calculate time range based on period
        now = timezone.now()
        if period == '24h':
            start_time = now - timedelta(hours=24)
            time_format = '%H:00'
            interval_minutes = 60
        elif period == '7d':
            start_time = now - timedelta(days=7)
            time_format = '%m-%d'
            interval_minutes = 24 * 60
        elif period == '30d':
            start_time = now - timedelta(days=30)
            time_format = '%m-%d'
            interval_minutes = 24 * 60
        else:
            start_time = now - timedelta(hours=24)
            time_format = '%H:00'
            interval_minutes = 60
        
        # Get traffic logs from the time range
        logs = TrafficLog.objects.filter(
            timestamp__gte=start_time
        ).order_by('timestamp')
        
        # Get current signal and zone data
        signals = TrafficSignal.objects.select_related('zone').all()
        zones = Zone.objects.all()
        
        # Generate time series data
        time_labels = []
        traffic_data = []
        congestion_data = []
        
        current_time = start_time
        while current_time <= now:
            time_labels.append(current_time.strftime(time_format))
            
            # Get logs for this time period
            period_end = current_time + timedelta(minutes=interval_minutes)
            period_logs = logs.filter(
                timestamp__gte=current_time,
                timestamp__lt=period_end
            )
            
            # Calculate averages for this period
            if period_logs.exists():
                avg_vehicles = period_logs.aggregate(
                    avg_count=models.Avg('vehicle_count')
                )['avg_count'] or 0
                avg_congestion = period_logs.aggregate(
                    avg_congestion=models.Avg('congestion_index')
                )['avg_congestion'] or 0
            else:
                # Generate realistic mock data if no logs
                hour = current_time.hour
                is_rush_hour = (7 <= hour <= 9) or (17 <= hour <= 19)
                avg_vehicles = (60 + random.randint(-20, 20)) if is_rush_hour else (25 + random.randint(-10, 15))
                avg_congestion = (0.7 + random.random() * 0.2) if is_rush_hour else (0.3 + random.random() * 0.3)
            
            traffic_data.append(round(avg_vehicles, 1))
            congestion_data.append(round(avg_congestion, 2))
            
            current_time += timedelta(minutes=interval_minutes)
        
        # Calculate peak hours (top 5 hours with most traffic)
        if period == '24h':
            peak_hours_data = []
            for i, label in enumerate(time_labels):
                if i < len(traffic_data):
                    peak_hours_data.append({
                        'hour': label,
                        'vehicles': traffic_data[i]
                    })
            
            # Sort by vehicle count and take top 5
            peak_hours_data.sort(key=lambda x: x['vehicles'], reverse=True)
            peak_hours = peak_hours_data[:5]
        else:
            # For longer periods, show daily peaks
            peak_hours = [
                {'hour': '08:00', 'vehicles': max(traffic_data) if traffic_data else 0},
                {'hour': '18:00', 'vehicles': sorted(traffic_data, reverse=True)[1] if len(traffic_data) > 1 else 0},
                {'hour': '09:00', 'vehicles': sorted(traffic_data, reverse=True)[2] if len(traffic_data) > 2 else 0},
                {'hour': '17:00', 'vehicles': sorted(traffic_data, reverse=True)[3] if len(traffic_data) > 3 else 0},
                {'hour': '12:00', 'vehicles': sorted(traffic_data, reverse=True)[4] if len(traffic_data) > 4 else 0}
            ]
        
        # Calculate signal efficiency
        signal_list = []
        for signal in signals:
            # Calculate efficiency based on congestion level and vehicle count
            base_efficiency = 90
            if signal.congestion_level == 'high':
                efficiency = base_efficiency - random.randint(15, 25)
            elif signal.congestion_level == 'medium':
                efficiency = base_efficiency - random.randint(5, 15)
            else:
                efficiency = base_efficiency - random.randint(0, 10)
            
            signal_list.append({
                'name': signal.name,
                'efficiency': max(efficiency, 50),  # Minimum 50% efficiency
                'vehicles': signal.vehicle_count,
                'congestion': signal.congestion_level
            })
        
        # Sort by efficiency
        signal_list.sort(key=lambda x: x['efficiency'], reverse=True)
        
        # Calculate zone performance
        zone_list = []
        for zone in zones:
            zone_signals = signals.filter(zone=zone)
            if zone_signals.exists():
                avg_congestion = zone_signals.aggregate(
                    avg_vehicles=models.Avg('vehicle_count')
                )['avg_vehicles'] or 0
                
                # Performance based on congestion (inverse relationship)
                performance = max(100 - (avg_congestion * 2), 50)
            else:
                performance = 75  # Default performance
            
            zone_list.append({
                'name': zone.name,
                'performance': round(performance)
            })
        
        # Overview statistics
        total_vehicles = sum(signal.vehicle_count for signal in signals)
        congested_signals = signals.filter(congestion_level='high').count()
        avg_efficiency = round(sum(s['efficiency'] for s in signal_list) / len(signal_list)) if signal_list else 0
        peak_vehicles = max(traffic_data) if traffic_data else 0
        
        analytics_data = {
            'overview': {
                'totalLogs': logs.count(),
                'avgEfficiency': avg_efficiency,
                'peakVehicles': round(peak_vehicles),
                'congestedSignals': congested_signals
            },
            'trends': {
                'labels': time_labels,
                'datasets': [
                    {
                        'label': 'Vehicle Count',
                        'data': traffic_data,
                        'borderColor': '#2563eb',
                        'backgroundColor': 'rgba(37, 99, 235, 0.1)',
                        'tension': 0.4,
                        'fill': True
                    },
                    {
                        'label': 'Congestion Index',
                        'data': congestion_data,
                        'borderColor': '#ef4444',
                        'backgroundColor': 'rgba(239, 68, 68, 0.1)',
                        'tension': 0.4,
                        'fill': True,
                        'yAxisID': 'y1'
                    }
                ]
            },
            'peakHours': peak_hours,
            'signals': signal_list,
            'zones': zone_list
        }
        
        return Response(analytics_data)


# Integration functions (same as before)PIView
from rest_framework.response import Response
from rest_framework import status, serializers
from django.conf import settings
import os
import json

# Import the appropriate models
try:
    if getattr(settings, 'ENABLE_GIS', False) or os.environ.get('ENABLE_GIS', '0') == '1':
        from .traffic_models import Zone, TrafficSignal, TrafficLog, VehicleDetection, AdaptiveSignalRule
        GIS_ENABLED = True
    else:
        from .models_fallback import Zone, TrafficSignal, TrafficLog, VehicleDetection, AdaptiveSignalRule
        GIS_ENABLED = False
except ImportError:
    from .models_fallback import Zone, TrafficSignal, TrafficLog, VehicleDetection, AdaptiveSignalRule
    GIS_ENABLED = False

from .models import VideoJob


class LandingView(TemplateView):
    """Main landing page for traffic management system"""
    template_name = 'landing.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get basic statistics
        context.update({
            'total_zones': Zone.objects.count(),
            'total_signals': TrafficSignal.objects.count(),
            'active_videos': VideoJob.objects.filter(status='running').count(),
            'recent_detections': VehicleDetection.objects.count(),
        })
        
        return context


class RaipurMapView(TemplateView):
    """Interactive map view for Raipur traffic management"""
    template_name = 'traffic/raipur_map_simple.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Raipur city center coordinates
        raipur_coords = {
            'lat': 21.2514,  # Raipur latitude
            'lng': 81.6091,  # Raipur longitude
            'zoom': 12
        }
        
        # Fetch traffic zones with coordinates from Supabase/database
        traffic_zones = []
        try:
            from .supabase_simple import get_supabase_service
            
            # Try Supabase first
            supabase = get_supabase_service()
            if supabase:
                zones_data = supabase.get_traffic_zones()
                logger.info(f"✅ Fetched {len(zones_data)} zones from Supabase")
            else:
                zones_data = []
            
            # Filter zones that have valid coordinates
            for zone_data in zones_data:
                if zone_data.get('latitude') and zone_data.get('longitude'):
                    try:
                        lat = float(zone_data['latitude'])
                        lng = float(zone_data['longitude'])
                        # Validate coordinates are in Raipur area (rough bounds)
                        if 20.5 <= lat <= 22.0 and 81.0 <= lng <= 82.5:
                            traffic_zones.append({
                                'id': zone_data.get('id'),
                                'name': zone_data.get('name', 'Unknown Zone'),
                                'zone_name': zone_data.get('zone_name') or zone_data.get('name', 'Unknown Zone'),
                                'latitude': lat,
                                'longitude': lng,
                                'congestion_level': zone_data.get('congestion_level', 'low'),
                                'avg_speed': zone_data.get('avg_speed', 0),
                                'vehicle_density': zone_data.get('vehicle_density', 0),
                                'description': zone_data.get('description', 'No description available'),
                            })
                    except (ValueError, TypeError) as e:
                        logger.warning(f"Invalid coordinates for zone {zone_data.get('name')}: {e}")
            
            logger.info(f"✅ Prepared {len(traffic_zones)} valid zones for map display")
            
        except Exception as e:
            logger.error(f"❌ Error fetching zones: {e}")
            # Fallback: try local database
            try:
                from .models_fallback import Zone
                local_zones = Zone.objects.all()
                logger.info(f"📦 Fallback: Found {local_zones.count()} zones in local database")
                # Note: local zones might not have coordinates
            except Exception as fallback_error:
                logger.error(f"❌ Fallback also failed: {fallback_error}")
        
        context.update({
            'page_title': 'Raipur Traffic Map',
            'map_center': f"[{raipur_coords['lat']}, {raipur_coords['lng']}]",
            'map_zoom': raipur_coords['zoom'],
            'raipur_coords': raipur_coords,
            'traffic_zones': traffic_zones,
            'zones_count': len(traffic_zones),
            'gis_enabled': GIS_ENABLED,
        })
        
        return context


class ZoneDashboardView(TemplateView):
    """Zone management dashboard"""
    template_name = 'traffic/analytics.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        zones = Zone.objects.all().prefetch_related('signals')
        
        context.update({
            'zones': zones,
            'congestion_stats': {
                'low': zones.filter(congestion_level='low').count(),
                'medium': zones.filter(congestion_level='medium').count(),
                'high': zones.filter(congestion_level='high').count(),
            }
        })
        
        return context


class SignalDetailView(TemplateView):
    """Detailed view for a specific traffic signal"""
    template_name = 'traffic/signal_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        signal_id = kwargs.get('signal_id')
        signal = get_object_or_404(TrafficSignal, id=signal_id)
        
        # Get recent logs
        recent_logs = signal.logs.all()[:50]
        
        context.update({
            'signal': signal,
            'recent_logs': recent_logs,
        })
        
        return context


# Fallback serializers for non-GIS mode
class ZoneSerializer(serializers.ModelSerializer):
    """Zone serializer for non-GIS mode"""
    bounds = serializers.SerializerMethodField()
    
    class Meta:
        model = Zone
        fields = ['id', 'name', 'congestion_level', 'avg_speed', 'vehicle_density', 'bounds']
    
    def get_bounds(self, obj):
        """Convert bounds_json to GeoJSON format for frontend"""
        if obj.bounds_json:
            return obj.bounds_json
        # Return default Raipur bounds if none set
        return {
            "type": "Polygon",
            "coordinates": [[[81.5, 21.2], [81.7, 21.2], [81.7, 21.3], [81.5, 21.3], [81.5, 21.2]]]
        }


class TrafficSignalSerializer(serializers.ModelSerializer):
    """Traffic signal serializer for non-GIS mode"""
    location = serializers.SerializerMethodField()
    zone_name = serializers.CharField(source='zone.name', read_only=True)
    
    class Meta:
        model = TrafficSignal
        fields = [
            'id', 'name', 'location', 'zone_name', 'current_state',
            'vehicle_count', 'congestion_level', 'signal_timing_ns',
            'signal_timing_ew', 'is_adaptive', 'last_updated'
        ]
    
    def get_location(self, obj):
        """Convert lat/lng to GeoJSON point"""
        return {
            "type": "Point",
            "coordinates": [obj.longitude, obj.latitude]
        }


# API Views
class ZoneListAPI(APIView):
    """API endpoint to list traffic zones from Supabase"""
    
    def get(self, request):
        try:
            # Import Supabase service
            from .supabase_simple import get_supabase_service
            
            # Fetch zones from Supabase
            supabase = get_supabase_service()
            zones = supabase.get_traffic_zones()
            
            # If Supabase fails, fall back to local database
            if not zones:
                logger.warning("Supabase returned no zones, falling back to local DB")
                from .models_fallback import Zone
                from .serializers import ZoneSerializer
                zones_queryset = Zone.objects.all()
                serializer = ZoneSerializer(zones_queryset, many=True)
                zones = serializer.data
            
            logger.info(f"✅ Returning {len(zones)} traffic zones")
            return Response(zones, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"❌ Error fetching zones: {str(e)}")
            
            # Try local database as fallback
            try:
                from .models_fallback import Zone
                from .serializers import ZoneSerializer
                zones_queryset = Zone.objects.all()
                serializer = ZoneSerializer(zones_queryset, many=True)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Exception as fallback_error:
                logger.error(f"❌ Fallback also failed: {str(fallback_error)}")
                return Response(
                    {"error": "Failed to fetch zones"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )


class TrafficSignalListAPI(APIView):
    """API endpoint to list traffic signals as GeoJSON"""
    
    def get(self, request):
        signals = TrafficSignal.objects.select_related('zone').all()
        serializer = TrafficSignalSerializer(signals, many=True)
        
        # Convert to GeoJSON format
        features = []
        for signal_data in serializer.data:
            feature = {
                "type": "Feature",
                "properties": {k: v for k, v in signal_data.items() if k != 'location'},
                "geometry": signal_data['location']
            }
            features.append(feature)
        
        geojson = {
            "type": "FeatureCollection",
            "features": features
        }
        
        return Response(geojson)


class RealtimeDataAPI(APIView):
    """API for real-time traffic data updates"""
    
    def get(self, request):
        # Get recent traffic data
        signals = TrafficSignal.objects.all()
        
        data = {
            'timestamp': models.functions.Now(),
            'signals': []
        }
        
        for signal in signals:
            signal_data = {
                'id': signal.id,
                'name': signal.name,
                'state': signal.current_state,
                'vehicle_count': signal.vehicle_count,
                'congestion_level': signal.congestion_level,
                'location': [signal.longitude, signal.latitude]
            }
            data['signals'].append(signal_data)
        
        return Response(data)


class TrafficStatsAPI(APIView):
    """API for comprehensive traffic statistics"""
    
    def get(self, request):
        signals = TrafficSignal.objects.all()
        zones = Zone.objects.all()
        recent_logs = TrafficLog.objects.all()[:100]  # Last 100 entries
        
        # Basic counts
        total_vehicles = sum(s.vehicle_count for s in signals)
        total_signals = signals.count()
        total_zones = zones.count()
        
        # Signal state distribution  
        signal_states = {
            'red': signals.filter(current_state='red').count(),
            'yellow': signals.filter(current_state='yellow').count(), 
            'green': signals.filter(current_state='green').count(),
            'unknown': signals.filter(current_state='unknown').count(),
        }
        
        # Congestion analysis
        congestion_summary = {
            'low': signals.filter(congestion_level='low').count(),
            'medium': signals.filter(congestion_level='medium').count(),
            'high': signals.filter(congestion_level='high').count(),
        }
        
        zone_summary = {
            'low': zones.filter(congestion_level='low').count(),
            'medium': zones.filter(congestion_level='medium').count(),
            'high': zones.filter(congestion_level='high').count(),
        }
        
        # Speed and performance metrics
        zone_speeds = [z.avg_speed for z in zones if z.avg_speed > 0]
        avg_speed = sum(zone_speeds) / max(len(zone_speeds), 1)
        
        min_speed = min(zone_speeds) if zone_speeds else 0
        max_speed = max(zone_speeds) if zone_speeds else 0
        
        # Traffic efficiency score (0-100)
        efficiency_score = min(100, max(0, 
            (avg_speed / 50.0) * 40 +  # Speed component (40%)
            (congestion_summary['low'] / max(total_signals, 1)) * 35 +  # Low congestion (35%)
            (signal_states['green'] / max(total_signals, 1)) * 25  # Green signals (25%)
        ) * 100)
        
        stats = {
            # Basic metrics
            'total_signals': total_signals,
            'total_zones': total_zones,
            'total_vehicles': total_vehicles,
            'active_signals': signals.filter(current_state__in=['green', 'yellow', 'red']).count(),
            
            # Signal distribution
            'signal_states': signal_states,
            'congestion_summary': congestion_summary,
            'zone_summary': zone_summary,
            
            # Performance metrics
            'avg_speed': round(avg_speed, 1),
            'min_speed': round(min_speed, 1),
            'max_speed': round(max_speed, 1),
            'efficiency_score': round(efficiency_score, 1),
            
            # Calculated metrics
            'avg_vehicles_per_signal': round(total_vehicles / max(total_signals, 1), 1),
            'congestion_percentage': round((congestion_summary['high'] / max(total_signals, 1)) * 100, 1),
            'green_signal_percentage': round((signal_states['green'] / max(total_signals, 1)) * 100, 1),
            
            # Meta info
            'timestamp': timezone.now().isoformat(),
            'total_logs': recent_logs.count(),
        }
        
        return Response(stats)


# Integration functions (same as before)
def sync_video_job_to_traffic_signal(video_job):
    """Sync video job results to traffic signal data"""
    if not video_job.result_json:
        return
    
    # Try to find associated traffic signal
    signals = TrafficSignal.objects.filter(
        camera_url__icontains=str(video_job.id)
    )
    
    if not signals.exists():
        # Create a new signal if none found
        signal = TrafficSignal.objects.create(
            name=f"Auto-Signal-Job-{video_job.id}",
            latitude=21.2514,  # Default Raipur coordinates
            longitude=81.6091,
            zone=Zone.objects.first() or Zone.objects.create(
                name="Default Zone",
                bounds_json={
                    "type": "Polygon",
                    "coordinates": [[[81.5, 21.2], [81.7, 21.2], [81.7, 21.3], [81.5, 21.3], [81.5, 21.2]]]
                }
            ),
            associated_video_job=video_job
        )
        signals = [signal]
    
    # Update signal data with detection results
    for signal in signals:
        if 'detections' in video_job.result_json:
            detections = video_job.result_json['detections']
            vehicle_count = len(detections)
            
            # Update signal
            signal.vehicle_count = vehicle_count
            signal.last_updated = models.functions.Now()
            
            # Determine congestion level
            if vehicle_count < 5:
                signal.congestion_level = 'low'
            elif vehicle_count < 15:
                signal.congestion_level = 'medium'
            else:
                signal.congestion_level = 'high'
            
            signal.save()
            
            # Create traffic log entry
            TrafficLog.objects.create(
                signal=signal,
                vehicle_count=vehicle_count,
                congestion_index=min(vehicle_count / 30.0, 1.0),
                signal_state=signal.current_state,
                metadata=video_job.result_json
            )


def get_current_traffic_data():
    """Get current traffic data for dashboard"""
    signals = TrafficSignal.objects.select_related('zone').all()
    
    data = {
        'total_signals': signals.count(),
        'congestion_summary': {
            'low': signals.filter(congestion_level='low').count(),
            'medium': signals.filter(congestion_level='medium').count(),
            'high': signals.filter(congestion_level='high').count(),
        },
        'total_vehicles': sum(s.vehicle_count for s in signals),
        'signals': []
    }
    
    for signal in signals:
        signal_data = {
            'id': signal.id,
            'name': signal.name,
            'zone': signal.zone.name,
            'location': [signal.longitude, signal.latitude],
            'state': signal.current_state,
            'vehicle_count': signal.vehicle_count,
            'congestion_level': signal.congestion_level,
        }
        data['signals'].append(signal_data)
    
    return data


class AdminSignalsView(TemplateView):
    """Admin view for managing traffic signals"""
    template_name = 'traffic/admin_signals.html'


class SignalsAPIView(View):
    """RESTful API for CRUD operations on traffic signals - uses Supabase as primary database"""
    
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def get(self, request, signal_id=None):
        """Get all signals or a specific signal from Supabase"""
        try:
            from .supabase_simple import get_supabase_service
            
            supabase = get_supabase_service()
            if not supabase:
                return JsonResponse({'error': 'Supabase not available'}, status=500)
            
            if signal_id:
                # Get single signal from Supabase
                signal = supabase.get_signal_by_id(signal_id)
                if not signal:
                    return JsonResponse({'error': 'Signal not found'}, status=404)
                
                return JsonResponse({
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Point',
                        'coordinates': [signal['longitude'], signal['latitude']]
                    },
                    'properties': {
                        'id': signal['id'],
                        'name': signal['name'],
                        'location': signal.get('location', ''),
                        'zone_name': signal.get('zone_name', 'Unknown'),
                        'signal_timing_ns': signal['signal_timing_ns'],
                        'signal_timing_ew': signal['signal_timing_ew'],
                        'current_state': signal['current_state'],
                        'is_adaptive': signal.get('is_adaptive', True),
                        'is_active': signal.get('is_active', True),
                        'vehicle_count': signal.get('vehicle_count', 0),
                        'congestion_level': signal.get('congestion_level', 'low'),
                        'last_updated': signal.get('last_updated'),
                    }
                })
            else:
                # Get all signals from Supabase
                signals = supabase.get_traffic_signals()
                features = []
                
                for signal in signals:
                    features.append({
                        'type': 'Feature',
                        'geometry': {
                            'type': 'Point',
                            'coordinates': [signal['longitude'], signal['latitude']]
                        },
                        'properties': {
                            'id': signal['id'],
                            'name': signal['name'],
                            'location': signal.get('location', ''),
                            'zone_name': signal.get('zone_name', 'Unknown'),
                            'signal_timing_ns': signal['signal_timing_ns'],
                            'signal_timing_ew': signal['signal_timing_ew'],
                            'current_state': signal['current_state'],
                            'is_adaptive': signal.get('is_adaptive', True),
                            'is_active': signal.get('is_active', True),
                            'vehicle_count': signal.get('vehicle_count', 0),
                            'congestion_level': signal.get('congestion_level', 'low'),
                            'last_updated': signal.get('last_updated'),
                        }
                    })
                
                return JsonResponse({
                    'type': 'FeatureCollection',
                    'features': features
                })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def post(self, request):
        """Create a new traffic signal in Supabase"""
        try:
            from .supabase_simple import get_supabase_service
            
            data = json.loads(request.body)
            logger.info(f"Creating signal with data: {data}")
            
            supabase = get_supabase_service()
            if not supabase:
                logger.error("Supabase service not available")
                return JsonResponse({'error': 'Supabase not available'}, status=500)
            
            # Create signal in Supabase
            signal_data = {
                'name': data.get('name'),
                'latitude': data.get('latitude'),
                'longitude': data.get('longitude'),
                'zone_name': data.get('zone_name', 'Raipur Central'),
                'signal_timing_ns': data.get('signal_timing_ns', 30),
                'signal_timing_ew': data.get('signal_timing_ew', 30),
                'current_state': data.get('current_state', 'unknown'),
                'is_adaptive': data.get('is_adaptive', True),
                'is_active': data.get('is_active', True),
                'location': data.get('location', ''),
            }
            
            result = supabase.create_signal(signal_data)
            
            if result:
                logger.info(f"Signal created successfully: {result['id']}")
                # Also sync to local Django database for backup
                try:
                    from .models_fallback import TrafficSignal, Zone
                    zone, _ = Zone.objects.get_or_create(
                        name=signal_data['zone_name'],
                        defaults={
                            'center_latitude': signal_data['latitude'],
                            'center_longitude': signal_data['longitude'],
                            'radius': 5000
                        }
                    )
                    TrafficSignal.objects.create(
                        id=result['id'],
                        name=signal_data['name'],
                        latitude=signal_data['latitude'],
                        longitude=signal_data['longitude'],
                        zone=zone,
                        signal_timing_ns=signal_data['signal_timing_ns'],
                        signal_timing_ew=signal_data['signal_timing_ew'],
                        current_state=signal_data['current_state'],
                        is_adaptive=signal_data['is_adaptive'],
                        is_active=signal_data['is_active'],
                        location=signal_data['location']
                    )
                    logger.info(f"Signal synced to local DB")
                except Exception as e:
                    logger.warning(f"Could not sync to local DB: {e}")
                
                return JsonResponse({
                    'message': 'Signal created successfully',
                    'id': result['id'],
                    'name': result['name']
                }, status=201)
            else:
                logger.error("Supabase returned no result when creating signal")
                return JsonResponse({
                    'error': 'Failed to create signal in Supabase. Check server logs for details.'
                }, status=400)
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in request: {e}")
            return JsonResponse({'error': 'Invalid JSON data'}, status=400)
        except Exception as e:
            logger.error(f"Error creating signal: {e}", exc_info=True)
            return JsonResponse({
                'error': f'Failed to create signal: {str(e)}'
            }, status=400)
    
    def put(self, request, signal_id):
        """Update an existing traffic signal in Supabase"""
        try:
            from .supabase_simple import get_supabase_service
            
            data = json.loads(request.body)
            
            supabase = get_supabase_service()
            if not supabase:
                return JsonResponse({'error': 'Supabase not available'}, status=500)
            
            # Update signal in Supabase
            result = supabase.update_signal(signal_id, data)
            
            if result:
                # Also update local Django database
                try:
                    from .models import TrafficSignal
                    signal = TrafficSignal.objects.filter(id=signal_id).first()
                    if signal:
                        for key, value in data.items():
                            if hasattr(signal, key):
                                setattr(signal, key, value)
                        signal.save()
                except Exception as e:
                    print(f"Warning: Could not sync to local DB: {e}")
                
                return JsonResponse({
                    'message': 'Signal updated successfully',
                    'id': result['id'],
                    'name': result['name']
                })
            else:
                return JsonResponse({'error': 'Signal not found'}, status=404)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    def delete(self, request, signal_id):
        """Delete a traffic signal from Supabase"""
        try:
            from .supabase_simple import get_supabase_service
            
            supabase = get_supabase_service()
            if not supabase:
                return JsonResponse({'error': 'Supabase not available'}, status=500)
            
            # Get signal name before deleting
            signal = supabase.get_signal_by_id(signal_id)
            signal_name = signal['name'] if signal else 'Unknown'
            
            # Delete from Supabase
            success = supabase.delete_signal(signal_id)
            
            if success:
                # Also delete from local Django database
                try:
                    from .models import TrafficSignal
                    TrafficSignal.objects.filter(id=signal_id).delete()
                except Exception as e:
                    print(f"Warning: Could not sync to local DB: {e}")
                
                return JsonResponse({
                    'message': f'Signal "{signal_name}" deleted successfully'
                })
            else:
                return JsonResponse({'error': 'Failed to delete signal'}, status=400)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)


class SupabaseSyncAPIView(View):
    """API endpoint to trigger Supabase sync"""
    
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self, request):
        """Sync all data with Supabase"""
        try:
            from .supabase_simple import SupabaseService
            from .models_fallback import Zone, TrafficSignal, TrafficLog
            
            logger.info("Starting Supabase sync...")
            supabase = SupabaseService()
            
            # Test connection
            if not supabase.test_connection():
                logger.error("Cannot connect to Supabase")
                return JsonResponse({
                    'error': 'Cannot connect to Supabase'
                }, status=500)
            
            sync_errors = []
            
            # Sync zones
            zones = Zone.objects.all()
            zones_synced = 0
            for zone in zones:
                try:
                    supabase.sync_zone(zone)
                    zones_synced += 1
                except Exception as e:
                    logger.error(f"Error syncing zone {zone.id}: {e}")
                    sync_errors.append(f"Zone {zone.name}: {str(e)}")
            
            # Sync signals
            signals = TrafficSignal.objects.all()
            signals_synced = 0
            for signal in signals:
                try:
                    supabase.sync_signal(signal)
                    signals_synced += 1
                except Exception as e:
                    logger.error(f"Error syncing signal {signal.id}: {e}")
                    sync_errors.append(f"Signal {signal.name}: {str(e)}")
            
            # Sync recent logs (last 100)
            logs = TrafficLog.objects.all().order_by('-timestamp')[:100]
            logs_synced = 0
            for log in logs:
                try:
                    supabase.sync_log(log)
                    logs_synced += 1
                except Exception as e:
                    logger.error(f"Error syncing log {log.id}: {e}")
                    sync_errors.append(f"Log {log.id}: {str(e)}")
            
            message = f'Successfully synced {zones_synced}/{zones.count()} zones, {signals_synced}/{signals.count()} signals, and {logs_synced}/{len(logs)} logs to Supabase'
            
            if sync_errors:
                logger.warning(f"Sync completed with {len(sync_errors)} errors")
                return JsonResponse({
                    'message': message,
                    'warnings': sync_errors[:5]  # Return first 5 errors
                }, status=200)
            
            logger.info(message)
            return JsonResponse({
                'message': message
            })
        except Exception as e:
            return JsonResponse({
                'error': f'Sync failed: {str(e)}'
            }, status=500)
