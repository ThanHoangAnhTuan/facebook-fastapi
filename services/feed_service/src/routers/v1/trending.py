from fastapi import APIRouter

router = APIRouter(prefix="/trending", tags=["trending"])


@router.get("/posts")
async def trending_posts():
    return {"message": "trending posts"}


@router.get("/hashtags")
async def trending_hashtags():
    return {"message": "trending hashtags"}


@router.get("/topics")
async def trending_topics():
    return {"message": "trending topics"}


@router.get("/users")
async def trending_users():
    return {"message": "trending users"}
