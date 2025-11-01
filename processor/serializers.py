from rest_framework import serializers
from .models import VideoJob, Camera


class VideoJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoJob
        fields = ['id', 'uploaded_file', 'status', 'progress', 'wants_gpu', 'allow_cpu_fallback', 'target_fps', 'frame_interval', 'result_file', 'result_json', 'logs', 'mask_json', 'created_at', 'started_at', 'finished_at']
        read_only_fields = ['status', 'progress', 'result_file', 'result_json', 'logs', 'created_at', 'started_at', 'finished_at']


class CameraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Camera
        fields = ['id', 'name', 'source_url', 'enabled']
