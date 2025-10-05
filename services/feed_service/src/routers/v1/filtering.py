from fastapi import APIRouter

router = APIRouter(prefix="/feed", tags=["feed"])


@router.put("/filters")
async def update_feed_filters():
    return {"message": "update feed filters"}


@router.get("/filters")
async def get_feed_filters():
    return {"message": "get feed filters"}


@router.post("/hide")
async def hide_content():
    return {"message": "hide content"}


@router.post("/block-source")
async def block_content_source():
    return {"message": "block content source"}
