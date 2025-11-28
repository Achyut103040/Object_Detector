# Object Detection Microservice Assessment

This project implements a microservice architecture for object detection using a UI backend and an AI backend, as per the technical assessment requirements.

## Architecture

The solution consists of two main components:

1.  **UI Backend Service (`ui_service`)**: 
    - Built with **Flask**.
    - Provides a web interface for users to upload images.
    - Communicates with the AI service to get predictions.
    - Displays the annotated image and JSON results.
    - Saves the output files to disk.

2.  **AI Backend Service (`ai_service`)**: 
    - Built with **FastAPI** for high performance.
    - Utilizes the **YOLOv8 Nano (`yolov8n`)** model from Ultralytics. This is a lightweight, open-source state-of-the-art model suitable for object detection on CPU.
    - Exposes a REST API endpoint `/detect` that accepts an image and returns detection results (bounding boxes, classes, confidence) and an annotated image.

## Prerequisites

- **Docker Desktop** (or Docker Engine + Docker Compose) must be installed and running.

## Project Structure

```
.
├── ai_service/             # AI Backend code
│   ├── Dockerfile
│   ├── main.py             # FastAPI application
│   └── requirements.txt
├── ui_service/             # UI Backend code
│   ├── Dockerfile
│   ├── app.py              # Flask application
│   ├── requirements.txt
│   └── templates/
│       └── index.html
├── output/                 # Generated results (JSON + Images)
├── docker-compose.yml      # Docker orchestration
└── README.md               # Documentation
```

## How to Run

1.  **Start the Application**:
    Open a terminal in the root directory of the project and run:
    ```bash
    docker-compose up --build
    ```
    *Note: The first run might take a few minutes to build the images and download the YOLO model.*

2.  **Access the UI**:
    Once the services are running, open your web browser and go to:
    **[http://localhost:5000](http://localhost:5000)**

3.  **Test the System**:
    - Click the "Choose File" button.
    - Select an image (jpg, png, etc.) from your computer.
    - Click "Detect Objects".
    - View the results on the screen.

4.  **Check Deliverables**:
    - The processed images (with bounding boxes) and corresponding JSON files are automatically saved in the `output/` folder in this project directory.

## Implementation Details

- **Model Choice**: I chose **YOLOv8n** (Nano) because it satisfies the "Lightweight Detection Model" requirement perfectly. It is extremely fast, accurate, and easy to deploy compared to older YOLOv3 implementations, while still being open-source.
- **Communication**: The services communicate over a Docker bridge network. The UI service sends a POST request with the image file to `http://ai_service:8000/detect`.
- **Data Persistence**: The `output/` folder is mounted as a volume in the UI container, ensuring that files saved by the container are accessible on your host machine.

## Troubleshooting

- If `docker-compose` is not found, ensure you have Docker Desktop installed and added to your PATH.
- If the AI service fails to start immediately, it might be downloading the model weights. Check the logs with `docker-compose logs -f`.
