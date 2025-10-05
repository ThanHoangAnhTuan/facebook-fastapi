from fastapi import APIRouter

router = APIRouter(prefix="/personalization", tags=["personalization"])


@router.get("/interests")
async def get_interests():
    return {"message": "get personalization interests"}


@router.put("/interests")
async def update_interests():
    return {"message": "update personalization interests"}


@router.get("/topics")
async def get_topics():
    return {"message": "get personalization topics"}


@router.put("/topics")
async def update_topics():
    return {"message": "update personalization topics"}
