# YOLOv8 Object Detection API & Web UI

A containerized application that performs real-time object detection using YOLOv8, FastAPI, and Streamlit.

## Project Structure

- `api/`: FastAPI application code and Dockerfile.
- `ui/`: Streamlit application code and Dockerfile.
- `models/`: YOLOv8 model files (downloaded automatically).
- `scripts/`: Helper scripts for model management.
- `output/`: Processed images with bounding boxes.
- `docker-compose.yml`: Orchestrates the services.

## Setup and Installation

1. **Clone the repository.**
2. **Create a `.env` file:**
   ```bash
   cp .env.example .env
   ```
3. **Build and start the containers:**
   ```bash
   docker-compose up --build -d
   ```

## Usage

- **API Health Check:** [http://localhost:8000/health](http://localhost:8000/health)
- **Web Interface:** [http://localhost:8501](http://localhost:8501)
- **Detection Endpoint:** POST to `http://localhost:8000/detect` with an image file and an optional `confidence_threshold`.

## API Documentation

- **GET /health**: Returns the system status.
- **POST /detect**: Performs object detection on the uploaded image.
  - **Request Body (multipart/form-data):**
    - `image`: Image file (jpg/png).
    - `confidence_threshold`: Float (default: 0.25).
  - **Response:**
    - `detections`: List of objects with boxes, labels, and scores.
    - `summary`: Counts of detected objects per class.

## Examples

The API saves the last annotated image to `output/last_annotated.jpg`.
