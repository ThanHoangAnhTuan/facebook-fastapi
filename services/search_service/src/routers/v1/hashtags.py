from fastapi import APIRouter

router = APIRouter(prefix="/search/hashtags", tags=["search-hashtags"])


@router.get("")
async def search_hashtags():
    return {"message": "search hashtags"}


@router.get("/trending")
async def trending_hashtags():
    return {"message": "trending hashtags"}


@router.get("/related")
async def related_hashtags():
    return {"message": "related hashtags"}
