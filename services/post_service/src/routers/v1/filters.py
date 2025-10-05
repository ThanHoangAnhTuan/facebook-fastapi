from fastapi import APIRouter

router = APIRouter(prefix="/posts", tags=["post-filters"])


@router.get("/trending")
async def trending_posts():
    return {"message": "trending posts"}


@router.get("/popular")
async def popular_posts():
    return {"message": "popular posts"}


@router.get("/recent")
async def recent_posts():
    return {"message": "recent posts"}
