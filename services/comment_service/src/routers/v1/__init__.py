from fastapi import APIRouter

from . import (
    comment_history,
    comment_interactions,
    comments,
    media,
    mentions,
    moderation,
    sorting,
    threads,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(comment_history.router)
router_v1.include_router(comment_interactions.router)
router_v1.include_router(comments.router)
router_v1.include_router(media.router)
router_v1.include_router(mentions.router)
router_v1.include_router(moderation.router)
router_v1.include_router(sorting.router)
router_v1.include_router(threads.router)

__all__ = ["router_v1"]
