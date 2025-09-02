from fastapi import APIRouter
from .routes import predictions, health
from .v1 import model_management

# Create main API router
api_router = APIRouter(prefix="/api/v1")

# Include route modules
api_router.include_router(predictions.router)
api_router.include_router(health.router)
api_router.include_router(model_management.router)

__all__ = ["api_router"]