"""
Django settings for the Object Detection and Tracking project.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-change-me-for-production-0bj3ct-tr4ck1ng"

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Local apps
    "detection",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
# App-level static files (detection/static/) are picked up automatically by the
# AppDirectoriesFinder, so no project-level STATICFILES_DIRS entry is required.
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Media files (uploaded videos)
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# -----------------------------------------------------------------------------
# Object detection / tracking configuration
# -----------------------------------------------------------------------------
# Detection backend: one of "yolov8", "yolov5", "opencv_dnn"
DETECTION_BACKEND = "yolov8"

# Confidence threshold for keeping a detection
DETECTION_CONFIDENCE = 0.4

# Ultralytics YOLOv8 weights (auto-downloaded on first use)
YOLOV8_WEIGHTS = "yolov8n.pt"

# YOLOv5 model name for torch.hub (auto-downloaded on first use)
YOLOV5_MODEL = "yolov5s"

# OpenCV DNN YOLO files (place these inside detection/ml/models/)
OPENCV_DNN_DIR = BASE_DIR / "detection" / "ml" / "models"
OPENCV_DNN_WEIGHTS = OPENCV_DNN_DIR / "yolov4.weights"
OPENCV_DNN_CONFIG = OPENCV_DNN_DIR / "yolov4.cfg"
OPENCV_DNN_NAMES = OPENCV_DNN_DIR / "coco.names"
