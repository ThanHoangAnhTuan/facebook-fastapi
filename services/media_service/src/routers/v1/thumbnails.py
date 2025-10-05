from fastapi import APIRouter

router = APIRouter(prefix="/media", tags=["thumbnails"])


@router.post("/thumbnails/generate")
async def generate_thumbnails():
    return {"message": "generate thumbnails"}


@router.get("/{media_id}/thumbnails")
async def list_thumbnails(media_id: str):
    return {"message": f"list thumbnails of {media_id}"}


@router.delete("/{media_id}/thumbnails/{size}")
async def delete_thumbnail(media_id: str, size: str):
    return {"message": f"delete thumbnail {size} of {media_id}"}
