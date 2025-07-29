# region				-----External Imports-----
import os
# endregion

# region				-----Internal Imports-----
from .django import *
from .project import *
from .third_party import *

# endregion
SECRET_KEY = os.environ.get(
    "SECRET_KEY", "django-insecure-f3b^5-n1zgjz&(6vl=uykrs6kppw1k)xov8)y^**!d0a-zp!l^"
)

DEBUG = True

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1,0.0.0.0").split(",")
    if h.strip()
]

DATABASES = {
    "default": {
        "PASSWORD": os.environ.get("DATABASE_PASSWORD"),
        "HOST": os.environ.get("DATABASE_HOST"),
        "NAME": os.environ.get("DATABASE_NAME"),
        "PORT": os.environ.get("DATABASE_PORT"),
        "USER": os.environ.get("DATABASE_USER"),
        "ENGINE": os.environ.get("ENGINE"),
        "ATOMIC_REQUESTS": True,
        "TEST": {
            "NAME": "tests",
        },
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

# Use in-memory cache for local dev unless Redis is explicitly enabled (avoids admin hanging when Redis/Memurai is not running)
if os.environ.get("USE_REDIS_CACHE", "").lower() not in ("1", "true", "yes"):
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        }
    }

print(">>> START PROJECT WITH LOCAL SETTINGS <<<")

# LOGGING["loggers"]["django.db.backends"] = {
#     "handlers": ["console"],
#     "level": "DEBUG",
#     "propagate": False,
# }