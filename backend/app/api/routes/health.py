from fastapi import APIRouter

from app.models.schemas import HealthResponse

router = APIRouter(prefix="/health", tags=["system"])


@router.get("", response_model=HealthResponse)
async def read_health() -> HealthResponse:
    """Return a simple heartbeat payload."""
    return HealthResponse(status="ok")
