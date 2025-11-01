#!/usr/bin/env python
"""Quick demo to run the YOLOV8Model.process() on a sample video.

Usage:
  .\.venv\Scripts\python.exe scripts\detect_demo.py

This will process `vids/1.mp4` and write annotated output to `results/annotated_1.mp4`
and JSON to `results/result_1.json`.
"""
import os
import json
import time
import sys

# ensure project root is on sys.path so ml_model package is importable when running the script
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from ml_model.yolov8_model import YOLOV8Model


def progress_cb(ev):
    # simple console progress printer
    evt = ev.get('event')
    if evt == 'counts':
        print(f"[progress] counts={ev.get('counts')} frames={ev.get('processed_frames')} elapsed={ev.get('elapsed_seconds')}")
    elif evt == 'finished':
        print('[progress] finished')
    else:
        print('[progress]', ev)


def main():
    src = os.path.join('vids', '1.mp4')
    out_dir = 'results'
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'annotated_1.mp4')

    print('loading model manager...')
    model = YOLOV8Model()
    print('estimating resources...')
    try:
        est = model.estimate_resources(src)
        print('estimation:', est)
    except Exception as e:
        print('estimation failed:', e)

    print('starting processing...')
    t0 = time.time()
    # set preview=True to display a live video window while processing (press 'q' to abort)
    res = model.process(src, out, use_gpu=False, progress_cb=progress_cb, mask=None, target_fps=30.0, preview=True)
    dt = time.time() - t0
    print('processing done in', dt, 'seconds')

    json_path = os.path.join(out_dir, 'result_1.json')
    with open(json_path, 'w', encoding='utf-8') as fh:
        json.dump(res, fh, indent=2)

    print('wrote', out, json_path)


if __name__ == '__main__':
    main()
