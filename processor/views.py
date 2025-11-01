from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.conf import settings
from .models import VideoJob, Camera
from .serializers import VideoJobSerializer, CameraSerializer
from .tasks import process_video_task, camera_stream_task
from rest_framework import generics
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from celery.result import AsyncResult
from tm_project.celery import app as celery_app


@method_decorator(csrf_exempt, name='dispatch')
class VideoUploadView(APIView):
    def post(self, request, format=None):
        file_obj = request.FILES.get('file')
        wants_gpu = request.data.get('wants_gpu', 'false').lower() in ('1', 'true', 'yes')
        allow_cpu_fallback = request.data.get('allow_cpu_fallback', 'true').lower() in ('1', 'true', 'yes')
        try:
            target_fps = float(request.data.get('target_fps', 5.0))
        except Exception:
            target_fps = 5.0
        # optional mask sent as JSON (either a string or object)
        mask = request.data.get('mask')
        try:
            import json as _json
            if mask and isinstance(mask, str):
                mask_parsed = _json.loads(mask)
            else:
                mask_parsed = mask
        except Exception:
            mask_parsed = None

        if not file_obj:
            return Response({'detail': 'No file uploaded.'}, status=status.HTTP_400_BAD_REQUEST)

        if getattr(settings, 'MAX_UPLOAD_SIZE', None) and file_obj.size > settings.MAX_UPLOAD_SIZE:
            return Response({'detail': 'File too large.'}, status=status.HTTP_400_BAD_REQUEST)

        job = VideoJob.objects.create(uploaded_file=file_obj, wants_gpu=wants_gpu, allow_cpu_fallback=allow_cpu_fallback, target_fps=target_fps, mask_json=mask_parsed)

        # enqueue processing task
        process_video_task.delay(job.id)

        serializer = VideoJobSerializer(job)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class VideoJobDetail(APIView):
    def get(self, request, pk, format=None):
        job = get_object_or_404(VideoJob, pk=pk)
        serializer = VideoJobSerializer(job)
        return Response(serializer.data)


@method_decorator(csrf_exempt, name='dispatch')
class CameraListView(generics.ListAPIView):
    """Return a list of cameras. Clients can use the `enabled` flag as a permission toggle."""
    queryset = Camera.objects.all()
    serializer_class = CameraSerializer


@method_decorator(csrf_exempt, name='dispatch')
class AssignCameraToStreamView(APIView):
    """Assign a camera to a stream panel. This creates a VideoJob and starts a background
    task that will pull frames from the camera and process them. Returns the created job.
    """
    def post(self, request, format=None):
        camera_id = request.data.get('camera_id')
        panel_id = request.data.get('panel_id')

        if not camera_id:
            return Response({'detail': 'camera_id required'}, status=status.HTTP_400_BAD_REQUEST)

        # If the client selected a local browser device (prefixed with 'local-'),
        # they should use the browser streaming flow instead of server-side camera assignment.
        if isinstance(camera_id, str) and camera_id.startswith('local-'):
            return Response({'detail': 'selected local device; use browser camera streaming option instead'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            camera = Camera.objects.get(pk=camera_id)
        except Camera.DoesNotExist:
            return Response({'detail': 'camera not found'}, status=status.HTTP_404_NOT_FOUND)

        if not camera.enabled:
            return Response({'detail': 'camera not enabled'}, status=status.HTTP_403_FORBIDDEN)

        # optional mask
        mask = request.data.get('mask')
        try:
            import json as _json
            if mask and isinstance(mask, str):
                mask_parsed = _json.loads(mask)
            else:
                mask_parsed = mask
        except Exception:
            mask_parsed = None

        # create job and enqueue camera streaming task (stub)
        # accept optional target_fps and allow_cpu_fallback from payload
        try:
            target_fps = float(request.data.get('target_fps', 5.0))
        except Exception:
            target_fps = 5.0
        allow_cpu_fallback = request.data.get('allow_cpu_fallback', 'true') in ('1', 'true', 'yes', True)
        job = VideoJob.objects.create(wants_gpu=False, allow_cpu_fallback=allow_cpu_fallback, target_fps=target_fps, mask_json=mask_parsed)
        camera_stream_task.delay(job.id, camera.source_url)

        serializer = VideoJobSerializer(job)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_exempt, name='dispatch')
class CancelJobView(APIView):
    """Cancel/terminate a running job."""
    def post(self, request, pk, format=None):
        job = get_object_or_404(VideoJob, pk=pk)
        
        # Try to revoke the Celery task if it has a task_id
        if hasattr(job, 'task_id') and job.task_id:
            celery_app.control.revoke(job.task_id, terminate=True, signal='SIGTERM')
        
        # Update job status
        job.status = 'cancelled'
        job.logs += '\n[CANCELLED] Job cancelled by user.\n'
        job.save()
        
        serializer = VideoJobSerializer(job)
        return Response(serializer.data, status=status.HTTP_200_OK)
