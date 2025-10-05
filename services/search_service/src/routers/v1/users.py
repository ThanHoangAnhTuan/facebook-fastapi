from fastapi import APIRouter

router = APIRouter(prefix="/search/users", tags=["search-users"])


@router.get("")
async def search_users():
    return {"message": "search users"}


@router.get("/advanced")
async def search_users_advanced():
    return {"message": "search users advanced"}


@router.get("/nearby")
async def search_users_nearby():
    return {"message": "search users nearby"}


@router.get("/verified")
async def search_users_verified():
    return {"message": "search users verified"}
