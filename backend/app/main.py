from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import detection, health
from app.core.config import settings
from app.cv.detector import PPEDetector


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.result_dir.mkdir(parents=True, exist_ok=True)

    app.state.detector = PPEDetector(
        model_path=str(settings.model_path),
        confidence=settings.confidence_threshold,
        device=settings.detection_device,
    )

    yield

    app.state.detector = None


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered PPE detection and workplace safety analysis.",
    lifespan=lifespan,
)

app.include_router(
    health.router,
    prefix=settings.api_prefix,
)

app.include_router(
    detection.router,
    prefix=settings.api_prefix,
)

@app.get("/")
def root():
    return {
        "message": "SafeSight AI API is running",
        "docs": "/docs",
    }
