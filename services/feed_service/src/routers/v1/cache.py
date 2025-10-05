from fastapi import APIRouter

router = APIRouter(prefix="/feed/cache", tags=["feed"])


@router.post("/warm")
async def cache_warm():
    return {"message": "feed cache warm"}


@router.delete("/clear")
async def cache_clear():
    return {"message": "feed cache clear"}
