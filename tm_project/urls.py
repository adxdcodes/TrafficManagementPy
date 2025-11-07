from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
import os

# Import the appropriate views based on GIS availability  
try:
    if getattr(settings, 'ENABLE_GIS', False) or os.environ.get('ENABLE_GIS', '0') == '1':
        from processor import traffic_views
    else:
        from processor import traffic_views_fallback as traffic_views
except ImportError:
    from processor import traffic_views_fallback as traffic_views

urlpatterns = [
    path('', traffic_views.LandingView.as_view(), name='home'),
    path('dashboard/', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),
    path('old/', TemplateView.as_view(template_name='upload.html'), name='old-interface'),
    
    # Traffic management URLs
    path('traffic/', include('processor.traffic_urls')),
    path('map/', traffic_views.RaipurMapView.as_view(), name='map'),
    path('analytics/', traffic_views.ZoneDashboardView.as_view(), name='analytics'),
    path('admin/signals/', traffic_views.AdminSignalsView.as_view(), name='admin_signals'),
    
    path('admin/', admin.site.urls),
    path('api/', include('processor.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
