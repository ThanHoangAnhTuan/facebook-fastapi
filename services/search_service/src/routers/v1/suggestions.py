from fastapi import APIRouter

router = APIRouter(prefix="/search/suggestions", tags=["search-suggestions"])


@router.get("")
async def search_suggestions():
    return {"message": "search suggestions"}


@router.get("/trending")
async def suggestions_trending():
    return {"message": "search suggestions trending"}


@router.post("/feedback")
async def suggestions_feedback():
    return {"message": "search suggestions feedback"}
