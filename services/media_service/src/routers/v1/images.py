from fastapi import APIRouter

router = APIRouter(prefix="/media/images", tags=["images"])


@router.post("/resize")
async def resize_image():
    return {"message": "resize image"}


@router.post("/crop")
async def crop_image():
    return {"message": "crop image"}


@router.post("/rotate")
async def rotate_image():
    return {"message": "rotate image"}


@router.post("/filter")
async def filter_image():
    return {"message": "filter image"}


@router.post("/compress")
async def compress_image():
    return {"message": "compress image"}
