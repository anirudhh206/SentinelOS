"""
API v1 router aggregation.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    health,
    predictions,
    intelligent,
    alerts,
    communities,
    analytics
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["health"])
api_router.include_router(predictions.router, prefix="/predictions", tags=["predictions"])
api_router.include_router(intelligent.router, prefix="/intelligent", tags=["intelligent"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(communities.router, prefix="/communities", tags=["communities"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])

__all__ = ["api_router"]