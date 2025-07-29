# region				-----External Imports-----
import os

# endregion

# region				-----Internal Imports-----
from .django import *
from .project import *
from .third_party import *

# endregion

SECRET_KEY = os.environ.get(
    "SECRET_KEY", "django-insecure-f3b^5-n1zgj1z&(6vl=uykrs6kppw1k)xov8)y^**!d0a-zp!l^"
)

DEBUG = False

ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
STATIC_URL = os.environ.get("STATIC_URL", "") + "/static/"
MEDIA_URL = os.environ.get("STATIC_URL", "") + "/media/"

DATABASES = {
    "default": {
        "PASSWORD": os.environ.get("DATABASE_PASSWORD"),
        "HOST": os.environ.get("DATABASE_HOST"),
        "NAME": os.environ.get("DATABASE_NAME"),
        "PORT": os.environ.get("DATABASE_PORT"),
        "USER": os.environ.get("DATABASE_USER"),
        "ENGINE": os.environ.get("ENGINE"),
        "ATOMIC_REQUESTS": True,
    }
}

CORS_ALLOWED_ORIGINS = os.environ.get(
    "CORS_ALLOWED_ORIGINS",
    "http://127.0.0.1:3000,http://127.0.0.1,http://localhost:3000,http://localhost",
).split(",")

CORS_ALLOWED_ORIGINS_REGEX = os.environ.get(
    "CORS_ALLOWED_ORIGINS_REGEX",
    "http://(127.0.0.1|localhost)(:3000)?",
)

CSRF_TRUSTED_ORIGINS = [
    f'http://{os.environ.get("BACKEND_DOMAIN")}',
    f'https://{os.environ.get("BACKEND_DOMAIN")}',
    "http://127.0.0.1:3000",
    "http://127.0.0.1",
    "http://localhost:3000",
    "http://localhost",
]

print(">>> START PROJECT WITH PROD SETTINGS <<<")
