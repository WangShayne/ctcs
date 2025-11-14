from fastapi import APIRouter

from . import ai_providers, health, projects, rag, test_cases


def get_api_router() -> APIRouter:
    """Compose versioned API routers."""
    router = APIRouter(prefix="/api")
    router.include_router(health.router)
    router.include_router(test_cases.router)
    router.include_router(rag.router)
    router.include_router(ai_providers.router)
    router.include_router(projects.router)
    return router
