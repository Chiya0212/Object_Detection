from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="VideoUpload",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(blank=True, max_length=120)),
                ("video", models.FileField(upload_to="uploads/")),
                (
                    "backend",
                    models.CharField(
                        choices=[
                            ("yolov8", "YOLOv8 (Ultralytics)"),
                            ("yolov5", "YOLOv5 (torch.hub)"),
                            ("opencv_dnn", "YOLO (OpenCV DNN)"),
                        ],
                        default="yolov8",
                        max_length=20,
                    ),
                ),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-uploaded_at"]},
        ),
    ]
