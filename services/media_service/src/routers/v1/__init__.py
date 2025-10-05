from fastapi import APIRouter

from . import (
    cdn,
    documents,
    images,
    media,
    permissions,
    storage,
    thumbnails,
    upload,
    videos,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(cdn.router)
router_v1.include_router(documents.router)
router_v1.include_router(images.router)
router_v1.include_router(media.router)
router_v1.include_router(permissions.router)
router_v1.include_router(storage.router)
router_v1.include_router(thumbnails.router)
router_v1.include_router(upload.router)
router_v1.include_router(videos.router)

__all__ = ["router_v1"]
