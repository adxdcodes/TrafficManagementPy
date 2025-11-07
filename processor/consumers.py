import os
from channels.generic.websocket import AsyncWebsocketConsumer, AsyncJsonWebsocketConsumer
import json
import cv2
import numpy as np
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


class CameraStreamConsumer(AsyncJsonWebsocketConsumer):
    """Real-time camera stream processing with YOLO detection"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.processing = False  # Track if currently processing a frame
        self.dropped_frames = 0
        self.processed_frames = 0
    
    async def connect(self):
        self.stream_id = self.scope['url_route']['kwargs']['stream_id']
        await self.accept()
        await self.send_json({'message': 'Camera stream connected', 'stream_id': self.stream_id})
    
    async def receive_json(self, content):
        """Receive frame from frontend and process with YOLO"""
        event_type = content.get('event')
        
        if event_type == 'frame':
            # Frame dropping: skip if still processing previous frame
            if self.processing:
                self.dropped_frames += 1
                if self.dropped_frames % 10 == 0:
                    print(f"⏭️ Stream {self.stream_id}: Dropped {self.dropped_frames} frames (backend busy)")
                return
            
            # Get frame data
            frame_b64 = content.get('frame')
            mask = content.get('mask')  # Optional polygon mask
            timestamp = content.get('timestamp')  # Frontend timestamp for latency tracking
            sequence = content.get('sequence')  # Frame sequence number
            
            if not frame_b64:
                await self.send_json({'error': 'No frame data'})
                return
            
            self.processing = True  # Mark as processing
            
            try:
                # Process frame in thread pool to avoid blocking event loop
                result = await sync_to_async(self._process_frame)(frame_b64, mask)
                
                if result.get('error'):
                    await self.send_json(result)
                else:
                    self.processed_frames += 1
                    await self.send_json({
                        'event': 'processed_frame',
                        'frame': result['frame'],
                        'counts': result['counts'],
                        'timestamp': timestamp,  # Return timestamp for latency calculation
                        'sequence': sequence,  # Return sequence for tracking
                        'processing_time_ms': result.get('processing_time_ms', 0)
                    })
                    
                    # Log performance every 20 frames
                    if self.processed_frames % 20 == 0:
                        drop_rate = (self.dropped_frames / (self.processed_frames + self.dropped_frames) * 100) if self.processed_frames > 0 else 0
                        avg_time = result.get('processing_time_ms', 0)
                        theoretical_fps = 1000 / avg_time if avg_time > 0 else 0
                        print(f"📊 Stream {self.stream_id}: {self.processed_frames} frames | Drop: {drop_rate:.1f}% | Avg: {avg_time:.0f}ms ({theoretical_fps:.1f} FPS max)")
                
            except Exception as e:
                import traceback
                await self.send_json({
                    'error': f'Processing error: {str(e)}',
                    'traceback': traceback.format_exc()
                })
            finally:
                self.processing = False  # Always reset processing flag
        
        elif event_type == 'stop':
            await self.send_json({'message': 'Stream stopped'})
            await self.close()
    
    def _process_frame(self, frame_b64, mask):
        """Synchronous frame processing with YOLO (runs in thread pool)"""
        import base64
        import time
        from ml_model.yolov8_model import YOLOV8Model
        
        start_time = time.time()
        
        try:
            # Decode base64 frame
            frame_bytes = base64.b64decode(frame_b64)
            nparr = np.frombuffer(frame_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                return {'error': 'Failed to decode frame'}
            
            # Initialize YOLO backend (singleton pattern)
            if not hasattr(self, 'backend'):
                from ml_model.yolov8_model import ModelManager
                manager = ModelManager()
                self.backend = manager.backend
            
            # Apply polygon mask BEFORE detection (black out areas outside mask)
            frame_for_detection = frame.copy()
            if mask:
                frame_for_detection = self._apply_polygon_mask(frame_for_detection, mask)
            
            # Process masked frame with YOLO
            detections = self.backend.detect(frame_for_detection)
            
            # Count vehicles (all detections are in mask since we masked the frame)
            vehicle_classes = ['car', 'truck', 'bus', 'motorcycle', 'vehicle']
            vehicles_in_mask = len([d for d in detections 
                                   if any(vc in d.get('class_name', '').lower() for vc in vehicle_classes)])
            
            # Draw detections on ORIGINAL frame (not masked) for better visibility
            annotated_frame = self._draw_detections(frame, detections, mask)
            
            # Encode processed frame back to base64 with optimized quality for performance
            _, buffer = cv2.imencode('.jpg', annotated_frame, [cv2.IMWRITE_JPEG_QUALITY, 70])  # Reduced from 85
            processed_b64 = base64.b64encode(buffer).decode('utf-8')
            
            processing_time_ms = (time.time() - start_time) * 1000
            
            return {
                'frame': processed_b64,
                'counts': {
                    'vehicles_in_mask': vehicles_in_mask,
                    'total_detections': len(detections)
                },
                'processing_time_ms': processing_time_ms
            }
            
        except Exception as e:
            import traceback
            return {
                'error': f'Frame processing error: {str(e)}',
                'traceback': traceback.format_exc()
            }
    
    def _apply_polygon_mask(self, frame, mask):
        """Apply polygon mask - black out everything outside the mask"""
        h, w = frame.shape[:2]
        
        # Create binary mask
        binary_mask = np.zeros((h, w), dtype=np.uint8)
        
        # Convert normalized polygon points to pixel coordinates
        points = np.array([[int(p['x'] * w), int(p['y'] * h)] for p in mask], np.int32)
        
        # Fill polygon with white (255) on binary mask
        cv2.fillPoly(binary_mask, [points], 255)
        
        # Apply mask to frame (keep polygon area, black out rest)
        masked_frame = cv2.bitwise_and(frame, frame, mask=binary_mask)
        
        return masked_frame
    
    def _point_in_polygon(self, x, y, polygon, frame_w, frame_h):
        """Check if point (x, y) is inside polygon (normalized coordinates)"""
        # Convert normalized polygon to pixel coordinates
        poly_pixels = [(p['x'] * frame_w, p['y'] * frame_h) for p in polygon]
        
        # Ray casting algorithm
        inside = False
        j = len(poly_pixels) - 1
        for i in range(len(poly_pixels)):
            xi, yi = poly_pixels[i]
            xj, yj = poly_pixels[j]
            
            if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                inside = not inside
            j = i
        
        return inside
    
    def _draw_detections(self, frame, detections, mask=None):
        """Draw bounding boxes on frame"""
        for det in detections:
            bbox = det.get('bbox')
            if bbox:
                x1, y1, x2, y2 = [int(v) for v in bbox]
                class_name = det.get('class_name', 'unknown')
                conf = det.get('conf', 0.0)
                
                # Draw box
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Draw label
                label = f"{class_name} {conf:.2f}"
                cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Draw mask polygon if provided
        if mask:
            h, w = frame.shape[:2]
            points = np.array([[int(p['x'] * w), int(p['y'] * h)] for p in mask], np.int32)
            cv2.polylines(frame, [points], True, (255, 0, 255), 2)
        
        return frame
    
    async def disconnect(self, close_code):
        # Cleanup
        if hasattr(self, 'backend'):
            del self.backend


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
