from django import forms
from .models import VideoUpload

class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = VideoUpload
        fields = ["title", "backend", "video"]
        widgets = {
            "title": forms.TextInput(
                attrs={"placeholder": "Optional title", "class": "field-input"}
            ),
            "backend": forms.Select(attrs={"class": "field-input"}),
            "video": forms.ClearableFileInput(
                attrs={"accept": "video/*", "class": "field-file"}
            ),
        }

    def clean_video(self):
        video = self.cleaned_data["video"]
        valid_ext = (".mp4", ".avi", ".mov", ".mkv", ".webm")
        if hasattr(video, "name") and not video.name.lower().endswith(valid_ext):
            raise forms.ValidationError(
                "Unsupported file type. Use one of: " + ", ".join(valid_ext)
            )
        return video
