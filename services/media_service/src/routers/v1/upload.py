from fastapi import APIRouter

router = APIRouter(prefix="/media", tags=["media-upload"])


@router.post("/upload")
async def upload_file():
    return {"message": "upload file"}


@router.post("/upload/chunk")
async def upload_chunk():
    return {"message": "upload chunk"}


@router.post("/upload/complete")
async def upload_complete():
    return {"message": "upload complete"}


@router.post("/upload/url")
async def presigned_url():
    return {"message": "get presigned url"}
