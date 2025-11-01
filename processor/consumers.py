import os
from channels.generic.websocket import AsyncWebsocketConsumer, AsyncJsonWebsocketConsumer
import json
from django.conf import settings
from asgiref.sync import sync_to_async
from .models import VideoJob
from .tasks import process_video_task
from channels.db import database_sync_to_async



class StreamConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.stream_id = self.scope['url_route']['kwargs']['stream_id']
        await self.accept()
        # create a job placeholder for this stream (no file yet)
        job = await database_sync_to_async(VideoJob.objects.create)(wants_gpu=False)
        self.job_id = job.id
        # join group to receive job updates
        self.group_name = f'job_{self.job_id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.send_json({'job_id': self.job_id, 'message': 'connected'})

    async def receive(self, text_data=None, bytes_data=None):
        # Expect binary frames (bytes_data) representing video chunks/frames.
        # For the stub we write bytes to a file and when a special text message 'end' arrives we enqueue processing.
        if bytes_data:
            path = os.path.join(settings.MEDIA_ROOT, 'streams', f'stream_{self.job_id}.bin')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            mode = 'ab'
            with open(path, mode) as f:
                f.write(bytes_data)
            await self.send_json({'job_id': self.job_id, 'received_bytes': len(bytes_data)})
            return

        if text_data:
            try:
                data = json.loads(text_data)
            except Exception:
                data = {'cmd': 'unknown'}

            cmd = data.get('cmd')
            # accept a mask message from the client and persist it to the job
            if cmd == 'mask':
                mask = data.get('mask')
                try:
                    # save mask JSON onto the VideoJob record
                    await database_sync_to_async(VideoJob.objects.filter(pk=self.job_id).update)(mask_json=mask)
                    await self.send_json({'job_id': self.job_id, 'message': 'mask_saved'})
                except Exception:
                    await self.send_json({'job_id': self.job_id, 'message': 'mask_save_failed'})
                return
            # accept meta information (wants_gpu, allow_cpu_fallback, target_fps)
            if cmd == 'meta':
                wants_gpu = data.get('wants_gpu')
                allow_cpu = data.get('allow_cpu_fallback')
                target_fps = data.get('target_fps')
                # normalize and persist
                update_fields = {}
                if wants_gpu is not None:
                    update_fields['wants_gpu'] = bool(wants_gpu)
                if allow_cpu is not None:
                    update_fields['allow_cpu_fallback'] = bool(allow_cpu)
                if target_fps is not None:
                    try:
                        update_fields['target_fps'] = float(target_fps)
                    except Exception:
                        pass
                if update_fields:
                    await database_sync_to_async(VideoJob.objects.filter(pk=self.job_id).update)(**update_fields)
                    await self.send_json({'job_id': self.job_id, 'message': 'meta_saved', 'meta': update_fields})
                else:
                    await self.send_json({'job_id': self.job_id, 'message': 'meta_ignored'})
                return
            if cmd == 'end':
                # pretend the bin file is our upload and enqueue processing
                bin_path = os.path.join(settings.MEDIA_ROOT, 'streams', f'stream_{self.job_id}.bin')
                # convert .bin to .mp4 name for result; real implementation would transcode
                await database_sync_to_async(VideoJob.objects.filter(pk=self.job_id).update)(uploaded_file=f'streams/stream_{self.job_id}.bin')
                process_video_task.delay(self.job_id)
                await self.send_json({'job_id': self.job_id, 'message': 'processing_enqueued'})
                return

            await self.send_json({'job_id': self.job_id, 'cmd_received': cmd})

    async def disconnect(self, close_code):
        # nothing special for now
        try:
            await self.channel_layer.group_discard(self.group_name, self.channel_name)
        except Exception:
            pass

    async def job_message(self, event):
        # Relay job updates from the channel layer to this websocket client
        # event contains keys like 'event', 'job_id', 'progress', 'result'
        await self.send(json.dumps(event))


class JobConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.job_id = self.scope['url_route']['kwargs']['job_id']
        self.group_name = f'job_{self.job_id}'
        await self.accept()
        # join group
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.send_json({'message': 'subscribed', 'job_id': int(self.job_id)})

    async def disconnect(self, close_code):
        try:
            await self.channel_layer.group_discard(self.group_name, self.channel_name)
        except Exception:
            pass

    async def job_message(self, event):
        await self.send(json.dumps(event))
