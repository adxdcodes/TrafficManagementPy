from celery import shared_task
from django.conf import settings
from .models import VideoJob
from .ml.yolo_stub import YOLOStub
import time
import os
from django.core.files import File
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import shutil
import json
def crop_video_to_bbox(input_path, mask_json, out_path):
    """
    Crop input video to the bounding box of the provided polygon mask_json.
    mask_json is expected to be a list of points [{'x':..., 'y':...}, ...]
    Coordinates may be normalized (0..1) or absolute pixels; this function
    interprets them relative to the video's size if normalized.
    """
    if not mask_json:
        return input_path

    try:
        # lazy import moviepy to avoid hard dependency at import time (devs may not have ffmpeg)
        from moviepy.editor import VideoFileClip
        clip = VideoFileClip(input_path)
        w, h = clip.w, clip.h
        # extract coords
        xs = []
        ys = []
        for p in mask_json:
            x = p.get('x')
            y = p.get('y')
            if x is None or y is None:
                continue
            # normalized? assume <=1
            if 0 <= x <= 1 and 0 <= y <= 1:
                xs.append(int(x * w))
                ys.append(int(y * h))
            else:
                xs.append(int(x))
                ys.append(int(y))

        if not xs or not ys:
            clip.close()
            return input_path

        x1 = max(0, min(xs))
        y1 = max(0, min(ys))
        x2 = min(w, max(xs))
        y2 = min(h, max(ys))

        # Ensure minimum size
        if x2 <= x1 or y2 <= y1:
            clip.close()
            return input_path

        cropped = clip.crop(x1=x1, y1=y1, x2=x2, y2=y2)
        # write with a small bitrate suitable for processing
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        cropped.write_videofile(out_path, codec='libx264', audio=False, verbose=False, logger=None)
        clip.close()
        cropped.close()
        return out_path
    except Exception as e:
        # if cropping fails, return original
        try:
            clip.close()
        except Exception:
            pass
        return input_path


@shared_task(bind=True)
def process_video_task(self, job_id):
    try:
        job = VideoJob.objects.get(pk=job_id)
    except VideoJob.DoesNotExist:
        return {'error': 'job not found'}

    job.status = 'running'
    job.started_at = None
    job.progress = 0
    job.save()

    # channel layer to notify websocket subscribers
    channel_layer = get_channel_layer()
    group_name = f'job_{job.id}'
    # notify that job started
    async_to_sync(channel_layer.group_send)(group_name, {
        'type': 'job.message',
        'event': 'started',
        'job_id': job.id,
    })

    model = YOLOStub(use_gpu=job.wants_gpu)

    # estimate
    estimate = model.estimate_resources(str(job.uploaded_file.path))
    job.logs += f"Estimate: {estimate}\n"
    job.save()

    async_to_sync(channel_layer.group_send)(group_name, {
        'type': 'job.message',
        'event': 'estimate',
        'job_id': job.id,
        'estimate': estimate,
    })

    # simulate processing with progress updates
    def on_progress(p):
        job.progress = int(p * 100)
        job.save()
        async_to_sync(channel_layer.group_send)(group_name, {
            'type': 'job.message',
            'event': 'progress',
            'job_id': job.id,
            'progress': job.progress,
        })

    input_path = str(job.uploaded_file.path)
    # if mask present, crop to its bounding box to reduce processing
    if job.mask_json:
        tmp_dir = os.path.join(settings.MEDIA_ROOT, 'tmp')
        os.makedirs(tmp_dir, exist_ok=True)
        tmp_path = os.path.join(tmp_dir, f'job_{job.id}_cropped.mp4')
        input_to_process = crop_video_to_bbox(input_path, job.mask_json, tmp_path)
    else:
        input_to_process = input_path

    result = model.process(input_to_process, settings.MEDIA_ROOT + f'/results/job_{job.id}.mp4', on_progress=on_progress)

    # attach result file if exists
    output_path = result.get('output_video')
    if output_path and os.path.exists(output_path):
        with open(output_path, 'rb') as f:
            django_file = File(f)
            job.result_file.save(os.path.basename(output_path), django_file, save=False)

    job.result_json = result.get('metadata')
    job.progress = 100
    job.status = 'success'
    job.finished_at = None
    job.logs += result.get('logs', '')
    job.save()

    # notify completion and send metadata + result file URL (if available)
    result_payload = {
        'metadata': job.result_json,
        'logs': job.logs,
    }
    if job.result_file:
        result_payload['result_file_url'] = job.result_file.url

    async_to_sync(channel_layer.group_send)(group_name, {
        'type': 'job.message',
        'event': 'finished',
        'job_id': job.id,
        'result': result_payload,
    })

    return {'status': 'ok', 'job': job.id}


@shared_task(bind=True)
def camera_stream_task(self, job_id, camera_url):
    """Stub task that 'streams' from a camera source URL into a job, then runs the model.

    For the MVP this simply waits a few seconds (simulating a short capture), writes a copy
    file to results, and runs the same YOLO stub processing. Replace with a real RTSP/HTTP
    capture pipeline (FFmpeg or OpenCV) in production.
    """
    try:
        job = VideoJob.objects.get(pk=job_id)
    except VideoJob.DoesNotExist:
        return {'error': 'job not found'}

    job.status = 'running'
    job.progress = 0
    job.save()

    channel_layer = get_channel_layer()
    group_name = f'job_{job.id}'
    async_to_sync(channel_layer.group_send)(group_name, {'type': 'job.message', 'event': 'started', 'job_id': job.id})

    # For the stub, if camera_url points to a local file, copy it; otherwise create a tiny dummy file
    out_dir = os.path.join(settings.MEDIA_ROOT, 'streams')
    os.makedirs(out_dir, exist_ok=True)
    target_path = os.path.join(out_dir, f'camera_stream_{job.id}.mp4')

    # If camera_url is a file path that exists, copy it. Else create a small binary file to simulate.
    if os.path.exists(camera_url):
        shutil.copy(camera_url, target_path)
    else:
        # simulate capture by writing some bytes
        with open(target_path, 'wb') as f:
            f.write(b'\x00' * 2048)

    # notify approx estimate and then run the regular process pipeline
    async_to_sync(channel_layer.group_send)(group_name, {'type': 'job.message', 'event': 'estimate', 'job_id': job.id, 'estimate': {'gpu': False}})

    model = YOLOStub(use_gpu=False)

    def on_progress(p):
        job.progress = int(p * 100)
        job.save()
        async_to_sync(channel_layer.group_send)(group_name, {'type': 'job.message', 'event': 'progress', 'job_id': job.id, 'progress': job.progress})

    # If a mask is present on the job, crop capture to mask bbox to reduce processing
    if job.mask_json:
        tmp_dir = os.path.join(settings.MEDIA_ROOT, 'tmp')
        os.makedirs(tmp_dir, exist_ok=True)
        tmp_path = os.path.join(tmp_dir, f'camera_{job.id}_cropped.mp4')
        target_to_process = crop_video_to_bbox(target_path, job.mask_json, tmp_path)
    else:
        target_to_process = target_path

    result = model.process(target_to_process, os.path.join(settings.MEDIA_ROOT, 'results', f'camera_result_{job.id}.mp4'), on_progress=on_progress)

    if os.path.exists(result.get('output_video')):
        with open(result.get('output_video'), 'rb') as f:
            django_file = File(f)
            job.result_file.save(os.path.basename(result.get('output_video')), django_file, save=False)

    job.result_json = result.get('metadata')
    job.progress = 100
    job.status = 'success'
    job.logs += result.get('logs', '')
    job.save()

    async_to_sync(channel_layer.group_send)(group_name, {'type': 'job.message', 'event': 'finished', 'job_id': job.id, 'result': {'metadata': job.result_json, 'logs': job.logs, 'result_file_url': job.result_file.url if job.result_file else None}})

    return {'status': 'ok', 'job': job.id, 'camera': camera_url}
