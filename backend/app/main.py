from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import get_api_router
from app.core.config import settings
from app.db.session import init_db

app = FastAPI(title=settings.app_name, version="0.1.0")

app.add_middleware(
  CORSMiddleware,
  allow_origins=settings.backend_cors_origins,
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

init_db()

app.include_router(get_api_router())
