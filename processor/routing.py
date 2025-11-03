from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/streams/(?P<stream_id>[^/]+)/$', consumers.StreamConsumer.as_asgi()),
    re_path(r'ws/camera/(?P<stream_id>[^/]+)/$', consumers.CameraStreamConsumer.as_asgi()),
    re_path(r'ws/jobs/(?P<job_id>[^/]+)/$', consumers.JobConsumer.as_asgi()),
]
