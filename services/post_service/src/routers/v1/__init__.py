from fastapi import APIRouter

from . import (
    drafts,
    filters,
    interactions,
    media,
    posts,
    reporting,
    sharing,
    tags,
    visibility,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(drafts.router)
router_v1.include_router(filters.router)
router_v1.include_router(interactions.router)
router_v1.include_router(media.router)
router_v1.include_router(posts.router)
router_v1.include_router(reporting.router)
router_v1.include_router(sharing.router)
router_v1.include_router(tags.router)
router_v1.include_router(visibility.router)

__all__ = ["router_v1"]
