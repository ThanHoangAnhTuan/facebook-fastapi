from fastapi import APIRouter

router = APIRouter(prefix="/feed", tags=["feed"])


@router.get("")
async def get_feed():
    return {"message": "get feed"}


@router.get("/refresh")
async def refresh_feed():
    return {"message": "refresh feed"}


@router.post("/customize")
async def customize_feed():
    return {"message": "customize feed"}


@router.get("/preview")
async def preview_feed():
    return {"message": "preview feed"}
