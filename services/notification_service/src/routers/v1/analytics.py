from fastapi import APIRouter

router = APIRouter(prefix="/notifications/analytics", tags=["Notification Analytics"])


@router.get("/stats")
async def analytics_stats():
    return {"message": "notification stats"}


@router.get("/engagement")
async def analytics_engagement():
    return {"message": "notification engagement"}
