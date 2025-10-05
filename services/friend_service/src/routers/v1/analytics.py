from fastapi import APIRouter

router = APIRouter(prefix="/friends/analytics", tags=["friends-analytics"])


@router.get("/mutual")
async def analytics_mutual():
    return {"message": "friends mutual analytics"}


@router.get("/growth")
async def analytics_growth():
    return {"message": "friends growth analytics"}


@router.get("/interactions")
async def analytics_interactions():
    return {"message": "friends interactions analytics"}
