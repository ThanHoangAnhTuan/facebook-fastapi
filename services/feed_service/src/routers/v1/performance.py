from fastapi import APIRouter

router = APIRouter(prefix="/feed", tags=["feed"])


@router.get("/performance")
async def feed_performance():
    return {"message": "feed performance"}
