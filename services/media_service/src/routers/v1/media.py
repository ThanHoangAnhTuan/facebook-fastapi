from fastapi import APIRouter

router = APIRouter(prefix="/media", tags=["media"])


@router.get("/{media_id}")
async def get_media(media_id: str):
    return {"message": f"get media {media_id}"}


@router.delete("/{media_id}")
async def delete_media(media_id: str):
    return {"message": f"delete media {media_id}"}


@router.put("/{media_id}")
async def update_media(media_id: str):
    return {"message": f"update media {media_id}"}


@router.get("")
async def list_my_media():
    return {"message": "list my media"}
