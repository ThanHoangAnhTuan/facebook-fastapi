from fastapi import APIRouter

router = APIRouter(prefix="/media/videos", tags=["videos"])


@router.post("/transcode")
async def transcode_video():
    return {"message": "transcode video"}


@router.post("/compress")
async def compress_video():
    return {"message": "compress video"}


@router.get("/{video_id}/formats")
async def video_formats(video_id: str):
    return {"message": f"formats of {video_id}"}


@router.post("/extract-audio")
async def extract_audio():
    return {"message": "extract audio"}
