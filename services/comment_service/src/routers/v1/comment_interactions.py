from fastapi import APIRouter

router = APIRouter(prefix="/comments/{comment_id}", tags=["Comment Interactions"])


@router.get("/stats")
async def comment_stats(comment_id: str):
    return {"message": f"stats for comment {comment_id}"}


@router.post("/pin")
async def pin_comment(comment_id: str):
    return {"message": f"pin comment {comment_id}"}


@router.delete("/pin")
async def unpin_comment(comment_id: str):
    return {"message": f"unpin comment {comment_id}"}
