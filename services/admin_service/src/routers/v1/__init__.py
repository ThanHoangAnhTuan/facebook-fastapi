from fastapi import APIRouter

from . import (
    analytics,
    audit,
    bulk,
    content,
    dashboard,
    permissions,
    reports,
    system,
    users,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(analytics.router)
router_v1.include_router(audit.router)
router_v1.include_router(bulk.router)
router_v1.include_router(content.router)
router_v1.include_router(dashboard.router)
router_v1.include_router(permissions.router)
router_v1.include_router(reports.router)
router_v1.include_router(system.router)
router_v1.include_router(users.router)

__all__ = ["router_v1"]
