from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["ok", "error"]
    app_name: str
    environment: str
    database: Literal["connected", "unavailable"]
