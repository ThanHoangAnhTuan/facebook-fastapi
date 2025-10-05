from fastapi import APIRouter

router = APIRouter(prefix="/media", tags=["media-permissions"])


@router.put("/{media_id}/permissions")
async def update_permissions(media_id: str):
    return {"message": f"update permissions of {media_id}"}


@router.get("/{media_id}/permissions")
async def get_permissions(media_id: str):
    return {"message": f"get permissions of {media_id}"}


@router.post("/{media_id}/share-link")
async def create_share_link(media_id: str):
    return {"message": f"create share link for {media_id}"}
