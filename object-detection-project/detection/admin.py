from django.contrib import admin

from .models import VideoUpload


@admin.register(VideoUpload)
class VideoUploadAdmin(admin.ModelAdmin):
    list_display = ("__str__", "backend", "uploaded_at")
    list_filter = ("backend", "uploaded_at")
    search_fields = ("title",)
