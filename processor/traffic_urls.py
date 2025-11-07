from django.urls import path
from django.conf import settings
import os

# Import the appropriate views based on GIS availability
try:
    if getattr(settings, 'ENABLE_GIS', False) or os.environ.get('ENABLE_GIS', '0') == '1':
        from . import traffic_views
    else:
        from . import traffic_views_fallback as traffic_views
except ImportError:
    from . import traffic_views_fallback as traffic_views

app_name = 'traffic'

urlpatterns = [
    # Map and dashboard views
    path('', traffic_views.RaipurMapView.as_view(), name='map'),
    path('zones/', traffic_views.ZoneDashboardView.as_view(), name='zones'),
    path('signal/<int:signal_id>/', traffic_views.SignalDetailView.as_view(), name='signal_detail'),
    
    # Admin panel
    path('admin/signals/', traffic_views.AdminSignalsView.as_view(), name='admin_signals'),
    
    # API endpoints
    path('api/zones/', traffic_views.ZoneListAPI.as_view(), name='api_zones'),
    path('api/signals/', traffic_views.SignalsAPIView.as_view(), name='api_signals_list'),
    path('api/signals/<int:signal_id>/', traffic_views.SignalsAPIView.as_view(), name='api_signals_detail'),
    path('api/supabase/sync/', traffic_views.SupabaseSyncAPIView.as_view(), name='api_supabase_sync'),
    path('api/realtime/', traffic_views.RealtimeDataAPI.as_view(), name='api_realtime'),
    path('api/stats/', traffic_views.TrafficStatsAPI.as_view(), name='api_stats'),
    path('api/analytics/', traffic_views.AnalyticsAPI.as_view(), name='api_analytics'),
]