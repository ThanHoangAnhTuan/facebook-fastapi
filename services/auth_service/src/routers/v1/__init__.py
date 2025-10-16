from fastapi import APIRouter

from . import (
    auth,
    health,
    oauth,
    password,
    permissions,
    sessions,
    tokens,
    verify,
)

router_v1 = APIRouter(prefix="/api/v1")


router_v1.include_router(auth.router)
router_v1.include_router(health.router)
router_v1.include_router(oauth.router)
router_v1.include_router(password.router)
router_v1.include_router(permissions.router)
router_v1.include_router(sessions.router)
router_v1.include_router(tokens.router)
router_v1.include_router(verify.router)


__all__ = ["router_v1"]
