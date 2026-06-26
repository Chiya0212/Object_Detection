"""
Class-based views for the Object Detection & Tracking app.

* ``DashboardView``  - landing page: choose a source, upload videos, pick a model
* ``WebcamView``     - dedicated page that embeds the live webcam stream
* ``VideoDetailView``- page that embeds the processed stream for one upload
* ``WebcamStreamView``  / ``VideoStreamView`` - the actual MJPEG streams
"""
from __future__ import annotations

from django.conf import settings
from django.http import StreamingHttpResponse
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DetailView, TemplateView
from django.views.generic.edit import CreateView

from .forms import VideoUploadForm
from .models import VideoUpload

MJPEG_CONTENT_TYPE = "multipart/x-mixed-replace; boundary=frame"


class DashboardView(CreateView):
    """Landing page with the upload form and a list of processed videos."""

    model = VideoUpload
    form_class = VideoUploadForm
    template_name = "detection/index.html"
    success_url = reverse_lazy("detection:dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["uploads"] = VideoUpload.objects.all()[:12]
        context["backends"] = VideoUpload.BACKEND_CHOICES
        context["default_backend"] = settings.DETECTION_BACKEND
        return context


class WebcamView(TemplateView):
    """Page that embeds the live server webcam stream."""

    template_name = "detection/stream.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Live Webcam"
        context["subtitle"] = "Real-time detection & tracking from the server camera"
        context["stream_url"] = reverse_lazy("detection:webcam_stream")
        context["source_kind"] = "webcam"
        return context


class VideoDetailView(DetailView):
    """Page that embeds the processed stream for a single uploaded video."""

    model = VideoUpload
    template_name = "detection/stream.html"
    context_object_name = "upload"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        obj = self.object
        context["title"] = obj.title or f"Video #{obj.pk}"
        context["subtitle"] = f"Backend: {obj.get_backend_display()}"
        context["stream_url"] = reverse_lazy("detection:video_stream", args=[obj.pk])
        context["source_kind"] = "file"
        return context


# -----------------------------------------------------------------------------
# Streaming endpoints (return multipart MJPEG)
# -----------------------------------------------------------------------------
class _BaseStreamView(View):
    """Shared helper that builds a StreamingHttpResponse from a processor."""

    def _stream(self, source, backend=None) -> StreamingHttpResponse:
        # Imported lazily so the heavy ML deps only load when streaming starts.
        from .ml.video_stream import VideoProcessor

        processor = VideoProcessor(source, backend=backend)
        response = StreamingHttpResponse(
            processor.mjpeg(), content_type=MJPEG_CONTENT_TYPE
        )
        response["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return response


class WebcamStreamView(_BaseStreamView):
    """MJPEG stream from the server's default webcam (device 0)."""

    def get(self, request, *args, **kwargs):
        backend = request.GET.get("backend") or settings.DETECTION_BACKEND
        return self._stream(0, backend=backend)


class VideoStreamView(_BaseStreamView):
    """MJPEG stream produced from a previously uploaded video file."""

    def get(self, request, pk, *args, **kwargs):
        upload = VideoUpload.objects.get(pk=pk)
        return self._stream(upload.video.path, backend=upload.backend)
