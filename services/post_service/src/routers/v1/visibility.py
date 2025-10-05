from fastapi import APIRouter

router = APIRouter(prefix="/posts", tags=["visibility"])


@router.put("/{post_id}/visibility")
async def update_visibility(post_id: str):
    return {"message": f"update visibility of {post_id}"}


@router.get("/{post_id}/visibility")
async def get_visibility(post_id: str):
    return {"message": f"get visibility of {post_id}"}
