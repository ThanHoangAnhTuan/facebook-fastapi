from fastapi import APIRouter

router = APIRouter(prefix="/feed/analytics", tags=["feed"])


@router.get("/engagement")
async def analytics_engagement():
    return {"message": "feed analytics engagement"}


@router.get("/reach")
async def analytics_reach():
    return {"message": "feed analytics reach"}


@router.post("/track-view")
async def analytics_track_view():
    return {"message": "track feed view"}
