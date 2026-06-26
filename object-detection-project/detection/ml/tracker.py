"""
Deep SORT tracking wrapper.

Uses the ``deep-sort-realtime`` package, which combines a Kalman-filter motion
model with a deep appearance descriptor so that object identities survive
short occlusions. Each call to :meth:`update` consumes the detections for one
frame and returns confirmed tracks with persistent IDs.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .detector import Detection


@dataclass
class Track:
    """A confirmed object track for a single frame."""

    track_id: int
    bbox: tuple[int, int, int, int]  # x1, y1, x2, y2
    label: str
    confidence: float


class DeepSortTracker:
    """Thin wrapper around deep_sort_realtime's DeepSort."""

    def __init__(self, max_age: int = 30, n_init: int = 3, max_iou_distance: float = 0.7):
        from deep_sort_realtime.deepsort_tracker import DeepSort

        self.tracker = DeepSort(
            max_age=max_age,
            n_init=n_init,
            max_iou_distance=max_iou_distance,
            embedder="mobilenet",
            half=True,
            bgr=True,
        )

    def update(self, detections: list[Detection], frame: np.ndarray) -> list[Track]:
        """Update the tracker with this frame's detections.

        Deep SORT expects detections as ``([left, top, w, h], confidence,
        class)`` tuples.
        """
        raw = [
            (det.to_ltwh(), det.confidence, det.label)
            for det in detections
        ]

        tracks = self.tracker.update_tracks(raw, frame=frame)

        results: list[Track] = []
        for track in tracks:
            if not track.is_confirmed():
                continue
            left, top, right, bottom = track.to_ltrb()
            results.append(
                Track(
                    track_id=int(track.track_id),
                    bbox=(int(left), int(top), int(right), int(bottom)),
                    label=track.get_det_class() or "object",
                    confidence=float(track.get_det_conf() or 0.0),
                )
            )
        return results
