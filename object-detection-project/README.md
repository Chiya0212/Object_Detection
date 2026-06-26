# VisionTrack — Object Detection & Tracking (Django)

Real-time object detection and tracking built with **Django** + **OpenCV**.
Each video frame is run through a pre-trained **YOLO** model, and objects are
followed across frames with **Deep SORT**, producing bounding boxes, class
labels, and persistent tracking IDs streamed live to the browser.

## Features

- 🎥 **Real-time video input** from a webcam or an uploaded video file (OpenCV).
- 🧠 **Three selectable detection backends**:
  - `yolov8` — Ultralytics YOLOv8 (default, recommended)
  - `yolov5` — YOLOv5 loaded via `torch.hub`
  - `opencv_dnn` — YOLO loaded with OpenCV's DNN module (no PyTorch)
- 🔗 **Deep SORT** tracking with stable IDs across occlusions.
- 🟩 Bounding boxes + labels + tracking IDs + live FPS overlay.
- 🌐 **Class-based views** and an external template / CSS / JS front-end.
- 📺 Frames streamed to the browser over **MJPEG** (`multipart/x-mixed-replace`).

## Project structure

```
.
├── manage.py
├── requirements.txt
├── config/                     # Django project (settings, urls, wsgi, asgi)
│   ├── settings.py
│   └── urls.py
└── detection/                  # Main app
    ├── views.py                # Class-based views (Dashboard, Webcam, Stream…)
    ├── models.py               # VideoUpload model
    ├── forms.py                # Upload form
    ├── urls.py
    ├── ml/
    │   ├── detector.py         # YOLOv8 / YOLOv5 / OpenCV-DNN backends
    │   ├── tracker.py          # Deep SORT wrapper
    │   └── video_stream.py     # Capture → detect → track → annotate → stream
    ├── templates/detection/    # base.html, index.html, stream.html
    └── static/detection/       # css/style.css, js/app.js
```

## Setup

> Requires Python 3.10+. A machine with a GPU is recommended for smooth FPS,
> but CPU works for testing.

```bash
# 1. Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. (optional) create an admin user
python manage.py createsuperuser

# 5. Run the development server
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

## Usage

- **Live webcam** — go to *Live Webcam*. This reads the server's default camera
  (device `0`), so run it on a machine with an attached webcam. It will not work
  on a headless cloud host.
- **Uploaded video** — on the dashboard, choose a detection backend, upload a
  clip (`.mp4`, `.avi`, `.mov`, `.mkv`, `.webm`), then open it to watch the
  annotated stream.

## Choosing a detection backend

Set the default in `config/settings.py`:

```python
DETECTION_BACKEND = "yolov8"   # "yolov8" | "yolov5" | "opencv_dnn"
DETECTION_CONFIDENCE = 0.4
```

Per-upload, the backend is chosen in the form. `yolov8` and `yolov5` download
their weights automatically on first run. For `opencv_dnn`, place the YOLO
`*.weights`, `*.cfg`, and `coco.names` files in `detection/ml/models/` (see the
README there).

## How it works

1. **Capture** — `cv2.VideoCapture` reads frames from the webcam or file.
2. **Detect** — the selected YOLO backend returns boxes for each frame.
3. **Track** — Deep SORT associates detections across frames and assigns IDs.
4. **Stream** — annotated frames are JPEG-encoded and pushed to the browser as
   an MJPEG multipart response.

## Notes

- MJPEG streaming holds a worker per active stream. For multiple concurrent
  viewers, run with an async/threaded server (e.g. `gunicorn`/`uvicorn` with
  several workers) or move inference to a background worker.
- This project is configured for local/development use (`DEBUG = True`).
  Harden settings before deploying to production.
