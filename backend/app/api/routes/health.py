from fastapi import APIRouter, Request

from app.schemas.detection import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check(request: Request):
    detector = getattr(request.app.state, "detector", None)

    return HealthResponse(
        status="healthy",
        model_loaded=detector is not None,
    )
