from fastapi import APIRouter

router = APIRouter(prefix="/comments", tags=["Mentions"])


@router.post("/{comment_id}/mentions")
async def add_mentions(comment_id: str):
    return {"message": f"add mentions in comment {comment_id}"}


@router.get("/{comment_id}/mentions")
async def get_mentions(comment_id: str):
    return {"message": f"get mentions in comment {comment_id}"}
