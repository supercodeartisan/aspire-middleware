"""
ASGI config for website project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.0/howto/deployment/asgi/
"""

import os
from pathlib import Path
import django
from django.conf import settings
from django.core.asgi import get_asgi_application

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware
from fastapi_pagination import add_pagination

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "website.settings")
django.setup()

from transactions.routers import api_router as transactions_api_router
from spreedly_integration.routers import api_router as spreedly_webhook_api_router
# from spreedly_payments.routers import api_router as spreedly_payments_api_router

# Project root (directory containing manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent

def get_application() -> FastAPI:
    app = FastAPI(debug=settings.DEBUG)

    @app.get("/", include_in_schema=False)
    def root():
        """Redirect root to Django admin when in DEBUG (local)."""
        if settings.DEBUG:
            return RedirectResponse(url="/django/admin/", status_code=302)
        return RedirectResponse(url="/admin/", status_code=302)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_origin_regex=settings.CORS_ALLOWED_ORIGINS_REGEX,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(transactions_api_router)
    app.include_router(spreedly_webhook_api_router)
    # app.include_router(spreedly_payments_api_router)
    app.mount("/django" if settings.DEBUG else "/", get_asgi_application())

    media_dir = BASE_DIR / "media"
    media_dir.mkdir(exist_ok=True)
    app.mount("/media", StaticFiles(directory=str(media_dir)), name="media")

    if settings.DEBUG:
        static_dir = BASE_DIR / "allstaticfiles"
        static_dir.mkdir(exist_ok=True)
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    add_pagination(app)

    return app


app = get_application()
