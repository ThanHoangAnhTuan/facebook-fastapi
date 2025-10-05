from fastapi import APIRouter

router = APIRouter(prefix="/search/analytics", tags=["search-analytics"])


@router.get("/popular")
async def analytics_popular_keywords():
    return {"message": "popular keywords"}


@router.get("/trends")
async def analytics_trends():
    return {"message": "search trends"}


@router.post("/track")
async def analytics_track():
    return {"message": "track search analytics"}
