from fastapi import APIRouter

router = APIRouter(prefix="/comments", tags=["Comment Media"])


@router.post("/{comment_id}/media")
async def add_media(comment_id: str):
    return {"message": f"add media to comment {comment_id}"}


@router.get("/{comment_id}/media")
async def get_media(comment_id: str):
    return {"message": f"get media of comment {comment_id}"}


@router.delete("/{comment_id}/media/{media_id}")
async def delete_media(comment_id: str, media_id: str):
    return {"message": f"delete media {media_id} of comment {comment_id}"}
