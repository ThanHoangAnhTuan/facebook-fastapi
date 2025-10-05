from fastapi import APIRouter

router = APIRouter(prefix="/comments", tags=["Threads"])


@router.post("/{comment_id}/reply")
async def reply_comment(comment_id: str):
    return {"message": f"reply to {comment_id}"}


@router.get("/{comment_id}/replies")
async def list_replies(comment_id: str):
    return {"message": f"list replies of {comment_id}"}


@router.get("/{comment_id}/thread")
async def get_thread(comment_id: str):
    return {"message": f"get thread of {comment_id}"}


@router.put("/{comment_id}/thread/collapse")
async def collapse_thread(comment_id: str):
    return {"message": f"collapse thread of {comment_id}"}


@router.put("/{comment_id}/thread/expand")
async def expand_thread(comment_id: str):
    return {"message": f"expand thread of {comment_id}"}
