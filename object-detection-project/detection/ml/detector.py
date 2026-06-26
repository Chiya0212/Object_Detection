"""
Object detection backends.

Three pre-trained backends are supported and selectable from settings:

    * "yolov8"      -> Ultralytics YOLOv8  (default, recommended)
    * "yolov5"      -> YOLOv5 via torch.hub
    * "opencv_dnn"  -> YOLO loaded with OpenCV's DNN module (no PyTorch)

Every backend exposes the same ``detect(frame)`` API and returns a list of
``Detection`` objects so the rest of the pipeline does not care which model
is running underneath.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from django.conf import settings


@dataclass
class Detection:
    """A single detection in one frame."""

    # Bounding box in absolute pixel coords: x, y, width, height
    bbox: tuple[float, float, float, float]
    confidence: float
    class_id: int
    label: str

    def to_ltwh(self) -> list[float]:
        """Return [left, top, width, height] - the format Deep SORT expects."""
        x, y, w, h = self.bbox
        return [float(x), float(y), float(w), float(h)]


# COCO class names (used as a fallback label source).
COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train",
    "truck", "boat", "traffic light", "fire hydrant", "stop sign",
    "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep", "cow",
    "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella", "handbag",
    "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball", "kite",
    "baseball bat", "baseball glove", "skateboard", "surfboard",
    "tennis racket", "bottle", "wine glass", "cup", "fork", "knife", "spoon",
    "bowl", "banana", "apple", "sandwich", "orange", "broccoli", "carrot",
    "hot dog", "pizza", "donut", "cake", "chair", "couch", "potted plant",
    "bed", "dining table", "toilet", "tv", "laptop", "mouse", "remote",
    "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
    "refrigerator", "book", "clock", "vase", "scissors", "teddy bear",
    "hair drier", "toothbrush",
]


class BaseDetector:
    """Common interface for every detection backend."""

    def __init__(self, confidence: float | None = None):
        self.confidence = (
            confidence if confidence is not None else settings.DETECTION_CONFIDENCE
        )

    def detect(self, frame: np.ndarray) -> list[Detection]:  # pragma: no cover
        raise NotImplementedError


class YOLOv8Detector(BaseDetector):
    """Ultralytics YOLOv8 backend."""

    def __init__(self, confidence: float | None = None):
        super().__init__(confidence)
        from ultralytics import YOLO

        self.model = YOLO(settings.YOLOV8_WEIGHTS)
        self.names = self.model.names

    def detect(self, frame: np.ndarray) -> list[Detection]:
        results = self.model.predict(frame, conf=self.confidence, verbose=False)
        detections: list[Detection] = []
        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = float(box.conf[0])
                class_id = int(box.cls[0])
                label = self.names.get(class_id, str(class_id))
                detections.append(
                    Detection(
                        bbox=(x1, y1, x2 - x1, y2 - y1),
                        confidence=conf,
                        class_id=class_id,
                        label=label,
                    )
                )
        return detections


class YOLOv5Detector(BaseDetector):
    """YOLOv5 backend loaded through torch.hub."""

    def __init__(self, confidence: float | None = None):
        super().__init__(confidence)
        import torch

        self.model = torch.hub.load("ultralytics/yolov5", settings.YOLOV5_MODEL, pretrained=True)
        self.model.conf = self.confidence
        self.names = self.model.names

    def detect(self, frame: np.ndarray) -> list[Detection]:
        # YOLOv5 expects RGB; OpenCV frames are BGR.
        results = self.model(frame[:, :, ::-1])
        detections: list[Detection] = []
        for *xyxy, conf, cls in results.xyxy[0].tolist():
            x1, y1, x2, y2 = xyxy
            class_id = int(cls)
            label = self.names[class_id] if isinstance(self.names, (list, dict)) else str(class_id)
            detections.append(
                Detection(
                    bbox=(x1, y1, x2 - x1, y2 - y1),
                    confidence=float(conf),
                    class_id=class_id,
                    label=label,
                )
            )
        return detections


class OpenCVDNNDetector(BaseDetector):
    """YOLO loaded with the OpenCV DNN module (pure OpenCV, no PyTorch)."""

    def __init__(self, confidence: float | None = None, nms_threshold: float = 0.4):
        super().__init__(confidence)
        import cv2

        self.cv2 = cv2
        self.nms_threshold = nms_threshold

        self.net = cv2.dnn.readNet(
            str(settings.OPENCV_DNN_WEIGHTS), str(settings.OPENCV_DNN_CONFIG)
        )
        self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
        self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

        layer_names = self.net.getLayerNames()
        out_layers = self.net.getUnconnectedOutLayers()
        self.output_layers = [layer_names[i - 1] for i in np.array(out_layers).flatten()]

        try:
            with open(settings.OPENCV_DNN_NAMES, "r", encoding="utf-8") as fh:
                self.classes = [line.strip() for line in fh if line.strip()]
        except OSError:
            self.classes = COCO_CLASSES

    def detect(self, frame: np.ndarray) -> list[Detection]:
        cv2 = self.cv2
        height, width = frame.shape[:2]

        blob = cv2.dnn.blobFromImage(
            frame, 1 / 255.0, (416, 416), swapRB=True, crop=False
        )
        self.net.setInput(blob)
        outputs = self.net.forward(self.output_layers)

        boxes: list[list[int]] = []
        confidences: list[float] = []
        class_ids: list[int] = []

        for output in outputs:
            for detection in output:
                scores = detection[5:]
                class_id = int(np.argmax(scores))
                confidence = float(scores[class_id])
                if confidence < self.confidence:
                    continue
                cx, cy, w, h = (
                    detection[0] * width,
                    detection[1] * height,
                    detection[2] * width,
                    detection[3] * height,
                )
                x = int(cx - w / 2)
                y = int(cy - h / 2)
                boxes.append([x, y, int(w), int(h)])
                confidences.append(confidence)
                class_ids.append(class_id)

        indices = cv2.dnn.NMSBoxes(
            boxes, confidences, self.confidence, self.nms_threshold
        )

        detections: list[Detection] = []
        for i in np.array(indices).flatten() if len(indices) else []:
            x, y, w, h = boxes[i]
            class_id = class_ids[i]
            label = self.classes[class_id] if class_id < len(self.classes) else str(class_id)
            detections.append(
                Detection(
                    bbox=(x, y, w, h),
                    confidence=confidences[i],
                    class_id=class_id,
                    label=label,
                )
            )
        return detections


_BACKENDS = {
    "yolov8": YOLOv8Detector,
    "yolov5": YOLOv5Detector,
    "opencv_dnn": OpenCVDNNDetector,
}

# Simple process-level cache so we only load each heavy model once.
_DETECTOR_CACHE: dict[str, BaseDetector] = {}


def get_detector(backend: str | None = None, confidence: float | None = None) -> BaseDetector:
    """Return a cached detector for the requested backend."""
    backend = (backend or settings.DETECTION_BACKEND).lower()
    if backend not in _BACKENDS:
        raise ValueError(
            f"Unknown detection backend '{backend}'. "
            f"Choose one of: {', '.join(_BACKENDS)}"
        )
    if backend not in _DETECTOR_CACHE:
        _DETECTOR_CACHE[backend] = _BACKENDS[backend](confidence=confidence)
    return _DETECTOR_CACHE[backend]
