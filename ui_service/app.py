from flask import Flask, render_template, request
import requests
import os
import json
import base64
from datetime import datetime

app = Flask(__name__)

# Configuration
# When running in Docker Compose, the hostname 'ai_service' will resolve to the AI container
AI_SERVICE_URL = os.environ.get("AI_SERVICE_URL", "http://ai_service:8000/detect")
OUTPUT_FOLDER = os.environ.get("OUTPUT_FOLDER", "/app/output")

# Ensure output directory exists
if not os.path.exists(OUTPUT_FOLDER):
    try:
        os.makedirs(OUTPUT_FOLDER)
    except OSError:
        # If we can't create it (e.g. permissions), we might be in a read-only env or mapped volume issue
        # But for this assessment, we assume we can write.
        pass

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "file" not in request.files:
            return "No file part"
        file = request.files["file"]
        if file.filename == "":
            return "No selected file"
        
        if file:
            # Send to AI Service
            # We need to reset the file pointer if we read it, but here we pass the stream directly
            files = {"file": (file.filename, file.stream, file.content_type)}
            try:
                response = requests.post(AI_SERVICE_URL, files=files)
                response.raise_for_status()
                data = response.json()
                
                detections = data.get("detections", [])
                image_base64 = data.get("image_base64", "")
                
                # Save results to output folder
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename_base = f"{os.path.splitext(file.filename)[0]}_{timestamp}"
                
                # Save JSON
                json_filename = f"{filename_base}.json"
                json_path = os.path.join(OUTPUT_FOLDER, json_filename)
                with open(json_path, "w") as f:
                    json.dump(detections, f, indent=4)
                
                # Save Image
                image_filename = f"{filename_base}.jpg"
                image_path = os.path.join(OUTPUT_FOLDER, image_filename)
                with open(image_path, "wb") as f:
                    f.write(base64.b64decode(image_base64))
                    
                return render_template("index.html", 
                                       detections=detections, 
                                       image_data=image_base64,
                                       json_file=json_filename,
                                       image_file=image_filename)
                                       
            except requests.exceptions.RequestException as e:
                return render_template("index.html", error=f"Error connecting to AI Service: {e}")

    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
