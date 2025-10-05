from fastapi import APIRouter

router = APIRouter(prefix="/reactions/analytics", tags=["Analytics"])


@router.get("/trending")
async def trending_reactions():
    return {"message": "trending reactions"}


@router.get("/popular")
async def popular_reactions():
    return {"message": "popular reactions"}
