from fastapi import APIRouter

router = APIRouter(prefix="/posts", tags=["reporting"])


@router.post("/{post_id}/report")
async def report_post(post_id: str):
    return {"message": f"report post {post_id}"}


@router.get("/reported")
async def list_reported_posts():
    return {"message": "list reported posts"}


@router.put("/{post_id}/moderate")
async def moderate_post(post_id: str):
    return {"message": f"moderate post {post_id}"}
