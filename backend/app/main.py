from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.v1 import chat, evaluation, health
from .core.config import get_settings

s = get_settings()
app = FastAPI(title="Arabic Document QA Assistant", version="2.0.0", docs_url=None if s.app_env == "production" else "/docs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=s.cors_list,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "X-Internal-Token"],
)

v1 = APIRouter(prefix="/api/v1")
v1.include_router(chat.router)
v1.include_router(health.router)
v1.include_router(evaluation.public)
v1.include_router(evaluation.internal)
app.include_router(v1)
app.include_router(health.router)  # /health and /health/ready at root as in the SRS
