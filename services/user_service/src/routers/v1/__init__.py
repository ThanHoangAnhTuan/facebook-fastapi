from fastapi import APIRouter

from . import (
    blocking,
    privacy,
    profiles,
    reporting,
    settings,
    users,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(blocking.router)
router_v1.include_router(privacy.router)
router_v1.include_router(profiles.router)
router_v1.include_router(reporting.router)
router_v1.include_router(settings.router)
router_v1.include_router(users.router)

__all__ = ["router_v1"]
