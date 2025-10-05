# package init
from fastapi import APIRouter

from .v1 import router_v1

routers = APIRouter()

routers.include_router(router_v1)

__all__ = ["routers"]
