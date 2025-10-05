from fastapi import APIRouter

router = APIRouter(prefix="/analytics/realtime", tags=["analytics-realtime"])


@router.get("/users")
async def realtime_users():
    return {"message": "realtime users"}


@router.get("/events")
async def realtime_events():
    return {"message": "realtime events"}


@router.get("/metrics")
async def realtime_metrics():
    return {"message": "realtime metrics"}


@router.get("/alerts")
async def realtime_alerts():
    return {"message": "realtime alerts"}
