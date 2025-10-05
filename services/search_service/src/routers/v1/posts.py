from fastapi import APIRouter

router = APIRouter(prefix="/search/posts", tags=["search-posts"])


@router.get("")
async def search_posts():
    return {"message": "search posts"}


@router.get("/advanced")
async def search_posts_advanced():
    return {"message": "search posts advanced"}


@router.get("/media")
async def search_posts_media():
    return {"message": "search posts media"}


@router.get("/location")
async def search_posts_location():
    return {"message": "search posts location"}
