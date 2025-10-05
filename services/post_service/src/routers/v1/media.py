from fastapi import APIRouter

router = APIRouter(prefix="/posts", tags=["media"])


@router.post("/{post_id}/media")
async def add_media(post_id: str):
    return {"message": f"add media to post {post_id}"}


@router.get("/{post_id}/media")
async def get_media(post_id: str):
    return {"message": f"get media of post {post_id}"}


@router.delete("/{post_id}/media/{media_id}")
async def delete_media(post_id: str, media_id: str):
    return {"message": f"delete media {media_id} of post {post_id}"}
