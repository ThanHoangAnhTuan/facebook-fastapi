from fastapi import APIRouter

router = APIRouter(prefix="/posts", tags=["sharing"])


@router.post("/{post_id}/share")
async def share_post(post_id: str):
    return {"message": f"share post {post_id}"}


@router.get("/{post_id}/shares")
async def list_shares(post_id: str):
    return {"message": f"list shares of {post_id}"}
