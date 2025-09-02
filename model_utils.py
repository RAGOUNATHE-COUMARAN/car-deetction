import cv2
import numpy as np
from ultralytics import YOLO
import easyocr
import io
from PIL import Image

def run_yolo_and_crop_and_annotate(model, image_bytes):
    # Convert image bytes to OpenCV format
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    # Run YOLO inference
    results = model(img_cv)

    crops = []
    annotated_img = img_cv.copy()

    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            # Crop detected region
            crop = annotated_img[y1:y2, x1:x2]
            crops.append(crop)
            # Draw rectangle
            cv2.rectangle(annotated_img, (x1, y1), (x2, y2), (0, 255, 0), 2)

    return annotated_img, crops

def run_ocr_on_crops(reader, crops):
    detected_texts = []
    for crop in crops:
        if crop.size == 0:
            continue
        results = reader.readtext(crop)
        for (_, text, conf) in results:
            detected_texts.append(text.strip())
    return detected_texts

def to_jpeg_bytes(image):
    _, buffer = cv2.imencode(".jpg", image)
    return buffer.tobytes()
