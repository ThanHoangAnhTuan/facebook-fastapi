from fastapi import APIRouter

from . import (
    algorithms,
    analytics,
    cache,
    feed,
    filtering,
    performance,
    personalization,
    recommendations,
    timeline,
    trending,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(algorithms.router)
router_v1.include_router(analytics.router)
router_v1.include_router(cache.router)
router_v1.include_router(feed.router)
router_v1.include_router(filtering.router)
router_v1.include_router(performance.router)
router_v1.include_router(personalization.router)
router_v1.include_router(recommendations.router)
router_v1.include_router(timeline.router)
router_v1.include_router(trending.router)

__all__ = ["router_v1"]
