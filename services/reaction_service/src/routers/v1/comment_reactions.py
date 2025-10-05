from fastapi import APIRouter

router = APIRouter(
    prefix="/comments/{comment_id}/reactions", tags=["Comment Reactions"]
)


@router.post("")
async def react_comment(comment_id: str):
    return {"message": f"react to comment {comment_id}"}


@router.get("")
async def list_comment_reactions(comment_id: str):
    return {"message": f"list reactions of comment {comment_id}"}


@router.delete("/me")
async def remove_my_comment_reaction(comment_id: str):
    return {"message": f"remove my reaction from comment {comment_id}"}
