from django.db import models


class VideoUpload(models.Model):
    """A user-uploaded video to run detection + tracking on."""

    BACKEND_CHOICES = [
        ("yolov8", "YOLOv8 (Ultralytics)"),
        ("yolov5", "YOLOv5 (torch.hub)"),
        ("opencv_dnn", "YOLO (OpenCV DNN)"),
    ]

    title = models.CharField(max_length=120, blank=True)
    video = models.FileField(upload_to="uploads/")
    backend = models.CharField(max_length=20, choices=BACKEND_CHOICES, default="yolov8")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self) -> str:
        return self.title or f"Video #{self.pk}"
