"""SecureDeploy API entrypoint."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, engine
from app.routers import health, scans

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (MVP — use Alembic for production migrations).
    Base.metadata.create_all(bind=engine)
    yield


settings = get_settings()
origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]

app = FastAPI(
    title="SecureDeploy API",
    description="DevSecOps static security scanning for public GitHub repositories.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # Lets browsers read Content-Disposition when API and UI are on different origins.
    expose_headers=["Content-Disposition"],
)

app.include_router(health.router, tags=["health"])
app.include_router(scans.router, prefix="/api", tags=["scans"])
