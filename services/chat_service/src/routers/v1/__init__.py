from fastapi import APIRouter

from . import (
    attachments,
    conversations,
    groups,
    history,
    messages,
    notification,
    privacy,
    reactions,
    search,
    status,
    typing,
    websocket,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(attachments.router)
router_v1.include_router(conversations.router)
router_v1.include_router(groups.router)
router_v1.include_router(history.router)
router_v1.include_router(messages.router)
router_v1.include_router(notification.router)
router_v1.include_router(privacy.router)
router_v1.include_router(reactions.router)
router_v1.include_router(search.router)
router_v1.include_router(status.router)
router_v1.include_router(typing.router)
router_v1.include_router(websocket.router)

__all__ = ["router_v1"]
