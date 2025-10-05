from fastapi import APIRouter

router = APIRouter(prefix="/search/groups", tags=["search-groups"])


@router.get("")
async def search_groups():
    return {"message": "search groups"}


@router.get("/category")
async def search_groups_by_category():
    return {"message": "search groups by category"}


@router.get("/location")
async def search_groups_by_location():
    return {"message": "search groups by location"}
