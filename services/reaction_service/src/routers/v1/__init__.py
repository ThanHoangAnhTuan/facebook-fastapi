from fastapi import APIRouter

from . import (
    aggregation,
    analytics,
    comment_reactions,
    post_reactions,
    reaction_history,
    reaction_types,
    reactions,
    realtime,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(aggregation.router)
router_v1.include_router(analytics.router)
router_v1.include_router(comment_reactions.router)
router_v1.include_router(post_reactions.router)
router_v1.include_router(reaction_history.router)
router_v1.include_router(reaction_types.router)
router_v1.include_router(reactions.router)
router_v1.include_router(realtime.router)

__all__ = ["router_v1"]
