import os
import io
import json
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from PIL import Image, ImageDraw
from ultralytics import YOLO
import torch
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="YOLOv8 Object Detection API")

# Load configuration
MODEL_PATH = os.getenv("MODEL_PATH", "models/yolov8n.pt")
CONFIDENCE_THRESHOLD_DEFAULT = float(os.getenv("CONFIDENCE_THRESHOLD_DEFAULT", "0.25"))
OUTPUT_DIR = "/app/output"

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load the YOLOv8 model on startup
try:
    model = YOLO(MODEL_PATH)
    print(f"Model loaded successfully from {MODEL_PATH}")
except Exception as e:
    print(f"Error loading model: {e}")
    # In a production environment, we might want to fail the startup here
    model = None

@app.get("/health")
def health_check():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {"status": "ok"}

@app.post("/detect")
async def detect_objects(
    image: UploadFile = File(...), 
    confidence_threshold: float = Form(None)
):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not initialized")

    if confidence_threshold is None:
        confidence_threshold = CONFIDENCE_THRESHOLD_DEFAULT

    # Validate file type
    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    try:
        # Read the uploaded image
        image_bytes = await image.read()
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        
        # Save a copy for annotation
        annotated_img = img.copy()
        draw = ImageDraw.Draw(annotated_img)

        # Perform inference
        results = model.predict(img, conf=confidence_threshold)
        
        detections = []
        summary = {}

        for result in results:
            boxes = result.boxes
            for box in boxes:
                # Get coordinates
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                label = model.names[int(box.cls)]
                score = float(box.conf)

                detections.append({
                    "box": [round(x1, 2), round(y1, 2), round(x2, 2), round(y2, 2)],
                    "label": label,
                    "score": round(score, 4)
                })

                # Update summary
                summary[label] = summary.get(label, 0) + 1

                # Draw on annotated image
                draw.rectangle([x1, y1, x2, y2], outline="red", width=3)
                draw.text((x1, y1), f"{label} {score:.2f}", fill="red")

        # Save annotated image
        output_path = os.path.join(OUTPUT_DIR, "last_annotated.jpg")
        annotated_img.save(output_path)

        return {
            "detections": detections,
            "summary": summary
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")
