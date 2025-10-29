import os
import django
import time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tm_project.settings')
django.setup()

from processor.ml.yolo_stub import YOLOStub

MEDIA = os.path.join(os.path.dirname(__file__), 'media')
os.makedirs(MEDIA, exist_ok=True)
in_path = os.path.join(MEDIA, 'dummy_input.mp4')
out_path = os.path.join(MEDIA, 'results', 'dummy_out.mp4')
os.makedirs(os.path.dirname(out_path), exist_ok=True)

# create a small dummy file
with open(in_path, 'wb') as f:
    f.write(b'\x00' * 1024)

model = YOLOStub(use_gpu=False)
print('Estimate:', model.estimate_resources(in_path))
res = model.process(in_path, out_path, on_progress=lambda p: print(f'progress {p}'))
print('Result metadata:', res)
print('Exists out file?', os.path.exists(out_path))
