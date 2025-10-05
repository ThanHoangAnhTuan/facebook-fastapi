from fastapi import APIRouter

router = APIRouter(prefix="", tags=["Comments"])


@router.post("/comments")
async def create_comment():
    return {"message": "create comment"}


@router.get("/comments/{comment_id}")
async def get_comment(comment_id: str):
    return {"message": f"get comment {comment_id}"}


@router.put("/comments/{comment_id}")
async def update_comment(comment_id: str):
    return {"message": f"update comment {comment_id}"}


@router.delete("/comments/{comment_id}")
async def delete_comment(comment_id: str):
    return {"message": f"delete comment {comment_id}"}


@router.get("/posts/{post_id}/comments")
async def list_comments_for_post(post_id: str):
    return {"message": f"list comments for post {post_id}"}
