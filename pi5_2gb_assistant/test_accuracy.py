import cv2
import urllib.request
import os
import numpy as np
from yolo_detector import YOLODetector

img_path = 'test_person.jpg'
if not os.path.exists(img_path):
    url = 'https://raw.githubusercontent.com/ultralytics/ultralytics/main/ultralytics/assets/bus.jpg'
    print("[INFO] Downloading test image (bus.jpg with people)...")
    urllib.request.urlretrieve(url, img_path)

img = cv2.imread(img_path)
print(f"[INFO] Image loaded: {img.shape}")

model_path = r'D:\Projects\SSIT\pi5_2gb_assistant\model_files\yolov8_assistive_92.onnx'
detector = YOLODetector(model_path=model_path, conf_threshold=0.25)
print(f"[INFO] Detector initialized with {len(detector.classes)} classes.")

detections = detector.detect(img)
print(f"\n[RESULTS] Found {len(detections)} objects:")
for i, d in enumerate(detections):
    print(f"  #{i+1}: {d['class']} ({d['confidence']*100:.1f}%) at {d['box']} zone={d['zone']}")
