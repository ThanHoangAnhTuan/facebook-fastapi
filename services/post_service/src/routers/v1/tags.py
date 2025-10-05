from fastapi import APIRouter

router = APIRouter(prefix="/posts", tags=["post-tags"])


@router.post("/{post_id}/tags")
async def add_tag(post_id: str):
    return {"message": f"add tag to post {post_id}"}


@router.get("/{post_id}/tags")
async def get_tags(post_id: str):
    return {"message": f"get tags of post {post_id}"}


@router.delete("/{post_id}/tags/{tag}")
async def delete_tag(post_id: str, tag: str):
    return {"message": f"delete tag {tag} of post {post_id}"}


@router.get("/tags/{tag}")
async def posts_by_tag(tag: str):
    return {"message": f"posts by tag {tag}"}
