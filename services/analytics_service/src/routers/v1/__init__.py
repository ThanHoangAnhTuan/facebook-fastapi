# package init
from fastapi import APIRouter

from . import (
    content_analytics,
    dashboards,
    events,
    export,
    insights,
    metrics,
    performance,
    predictive,
    realtime,
    reports,
    user_analytics,
)

router_v1 = APIRouter(prefix="/api/v1")

router_v1.include_router(content_analytics.router)
router_v1.include_router(dashboards.router)
router_v1.include_router(events.router)
router_v1.include_router(export.router)
router_v1.include_router(insights.router)
router_v1.include_router(metrics.router)
router_v1.include_router(performance.router)
router_v1.include_router(predictive.router)
router_v1.include_router(realtime.router)
router_v1.include_router(reports.router)
router_v1.include_router(user_analytics.router)

__all__ = ["router_v1"]
