from fastapi import FastAPI, File, UploadFile
from ultralytics import YOLO
from PIL import Image, ImageDraw
import io
import json
import base64

app = FastAPI()

# Load a lightweight model (YOLOv8 nano) - it will download on first run
model = YOLO("yolov8n.pt") 

@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    # Read image
    image_data = await file.read()
    image = Image.open(io.BytesIO(image_data))

    # Perform detection
    results = model(image)
    
    # Process results
    detections = []
    
    # We can also draw the boxes on the image to return it if needed, 
    # but the requirement asks for JSON. 
    # We will return JSON. The UI service can draw boxes or we can return a base64 image too.
    # Let's return both JSON and a base64 encoded annotated image for convenience.
    
    annotated_image = image.copy()
    draw = ImageDraw.Draw(annotated_image)

    for result in results:
        for box in result.boxes:
            # Bounding box
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            
            # Class and Confidence
            c = int(box.cls.item())
            conf = box.conf.item()
            label = model.names[c]
            
            detections.append({
                "label": label,
                "confidence": conf,
                "bbox": [x1, y1, x2, y2]
            })
            
            # Draw on image
            draw.rectangle([x1, y1, x2, y2], outline="red", width=3)
            draw.text((x1, y1), f"{label} {conf:.2f}", fill="red")

    # Convert annotated image to base64
    buffered = io.BytesIO()
    annotated_image.save(buffered, format="JPEG")
    img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

    return {
        "detections": detections,
        "image_base64": img_str
    }

@app.get("/")
def read_root():
    return {"message": "AI Service is running"}
