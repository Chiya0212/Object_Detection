"""
Real-time video pipeline.

Reads frames from a webcam or a video file with OpenCV, runs the configured
detector on each frame, updates the Deep SORT tracker, draws bounding boxes
with class labels + tracking IDs, and yields JPEG-encoded frames suitable for
an HTTP multipart (MJPEG) response.
"""
from __future__ import annotations

import time
from typing import Generator

import cv2
import numpy as np

from .detector import get_detector
from .tracker import DeepSortTracker, Track

# A small, stable palette so each track ID gets a consistent colour.
_PALETTE = np.array(
    [
        [56, 176, 0], [0, 122, 255], [255, 149, 0], [255, 45, 85],
        [88, 86, 214], [255, 204, 0], [52, 199, 89], [175, 82, 222],
        [255, 59, 48], [90, 200, 250], [100, 210, 80], [200, 120, 30],
    ],
    dtype=np.uint8,
)


def _color_for_id(track_id: int) -> tuple[int, int, int]:
    color = _PALETTE[track_id % len(_PALETTE)]
    return int(color[0]), int(color[1]), int(color[2])


def _draw_track(frame: np.ndarray, track: Track) -> None:
    x1, y1, x2, y2 = track.bbox
    color = _color_for_id(track.track_id)

    # Bounding box
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

    # Label with class name + tracking ID
    caption = f"#{track.track_id} {track.label} {track.confidence:.2f}"
    (tw, th), baseline = cv2.getTextSize(caption, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
    cv2.rectangle(frame, (x1, y1 - th - baseline - 4), (x1 + tw + 4, y1), color, -1)
    cv2.putText(
        frame,
        caption,
        (x1 + 2, y1 - baseline - 2),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )


class VideoProcessor:
    """Detect + track over a video source and stream annotated frames."""

    def __init__(self, source, backend: str | None = None):
        """``source`` may be an int webcam index or a path to a video file."""
        self.source = source
        self.detector = get_detector(backend)
        self.tracker = DeepSortTracker()

    def _open(self) -> cv2.VideoCapture:
        cap = cv2.VideoCapture(self.source)
        if not cap.isOpened():
            raise RuntimeError(f"Could not open video source: {self.source!r}")
        return cap

    def frames(self) -> Generator[np.ndarray, None, None]:
        """Yield annotated BGR frames until the source is exhausted."""
        cap = self._open()
        prev_time = time.time()
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break

                detections = self.detector.detect(frame)
                tracks = self.tracker.update(detections, frame)

                for track in tracks:
                    _draw_track(frame, track)

                # FPS + active track count overlay
                now = time.time()
                fps = 1.0 / max(now - prev_time, 1e-6)
                prev_time = now
                overlay = f"FPS: {fps:4.1f}   Tracks: {len(tracks)}"
                cv2.putText(
                    frame, overlay, (12, 28), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (0, 0, 0), 4, cv2.LINE_AA,
                )
                cv2.putText(
                    frame, overlay, (12, 28), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (255, 255, 255), 1, cv2.LINE_AA,
                )

                yield frame
        finally:
            cap.release()

    def mjpeg(self) -> Generator[bytes, None, None]:
        """Yield multipart MJPEG chunks for a streaming HttpResponse."""
        for frame in self.frames():
            ok, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if not ok:
                continue
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
            )
