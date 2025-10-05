from fastapi import APIRouter

router = APIRouter(prefix="/posts/{post_id}/comments", tags=["Comment Sorting"])


@router.get("/top")
async def comments_top(post_id: str):
    return {"message": f"top comments for post {post_id}"}


@router.get("/recent")
async def comments_recent(post_id: str):
    return {"message": f"recent comments for post {post_id}"}


@router.get("/oldest")
async def comments_oldest(post_id: str):
    return {"message": f"oldest comments for post {post_id}"}
