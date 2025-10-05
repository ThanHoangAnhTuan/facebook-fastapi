from fastapi import APIRouter

router = APIRouter(prefix="/comments", tags=["Moderation"])


@router.post("/{comment_id}/report")
async def report_comment(comment_id: str):
    return {"message": f"report comment {comment_id}"}


@router.get("/reported")
async def list_reported_comments():
    return {"message": "list reported comments"}


@router.put("/{comment_id}/moderate")
async def moderate_comment(comment_id: str):
    return {"message": f"moderate comment {comment_id}"}


@router.put("/{comment_id}/hide")
async def hide_comment(comment_id: str):
    return {"message": f"hide comment {comment_id}"}


@router.put("/{comment_id}/show")
async def show_comment(comment_id: str):
    return {"message": f"show comment {comment_id}"}
