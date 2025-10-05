from fastapi import APIRouter

from . import (
    analytics,
    filters,
    groups,
    hashtags,
    posts,
    search,
    suggestions,
    users,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(analytics)
router_v1.include_router(filters)
router_v1.include_router(groups)
router_v1.include_router(hashtags)
router_v1.include_router(posts)
router_v1.include_router(search)
router_v1.include_router(suggestions)
router_v1.include_router(users)

__all__ = ["router_v1"]
