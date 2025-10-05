from fastapi import APIRouter

from . import (
    analytics,
    blocking,
    followers,
    friends,
    lists,
    privacy,
    requests,
    suggestions,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(analytics.router)
router_v1.include_router(blocking.router)
router_v1.include_router(followers.router)
router_v1.include_router(friends.router)
router_v1.include_router(lists.router)
router_v1.include_router(privacy.router)
router_v1.include_router(requests.router)
router_v1.include_router(suggestions.router)

__all__ = ["router_v1"]
