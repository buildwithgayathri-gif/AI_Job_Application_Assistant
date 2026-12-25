from fastapi import FastAPI

from app.api.v1 import health
from app.core.config import get_settings

app = FastAPI(title=get_settings().app_name, version="0.1.0")

app.include_router(health.router, prefix="/api/v1")
