from fastapi import APIRouter

router = APIRouter(prefix="/posts", tags=["interactions"])


@router.get("/{post_id}/stats")
async def post_stats(post_id: str):
    return {"message": f"stats for post {post_id}"}


@router.get("/{post_id}/views")
async def post_views(post_id: str):
    return {"message": f"views for post {post_id}"}


@router.post("/{post_id}/view")
async def mark_view(post_id: str):
    return {"message": f"mark view for post {post_id}"}
