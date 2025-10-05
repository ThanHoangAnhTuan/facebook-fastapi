from fastapi import APIRouter

from . import (
    analytics,
    categories,
    delivery,
    email,
    notifications,
    preferences,
    push,
    sms,
    templates,
    websocket,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(analytics.router)
router_v1.include_router(categories.router)
router_v1.include_router(delivery.router)
router_v1.include_router(email.router)
router_v1.include_router(notifications.router)
router_v1.include_router(preferences.router)
router_v1.include_router(push.router)
router_v1.include_router(sms.router)
router_v1.include_router(templates.router)
router_v1.include_router(websocket.router)

__all__ = ["router_v1"]
