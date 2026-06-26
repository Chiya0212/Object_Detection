from django.urls import path
from . import views

app_name = "detection"

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    path("webcam/", views.WebcamView.as_view(), name="webcam"),
    path("video/<int:pk>/", views.VideoDetailView.as_view(), name="video_detail"),
    # Streaming endpoints
    path("stream/webcam/", views.WebcamStreamView.as_view(), name="webcam_stream"),
    path("stream/video/<int:pk>/", views.VideoStreamView.as_view(), name="video_stream"),
]
