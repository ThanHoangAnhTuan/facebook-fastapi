from fastapi import APIRouter

router = APIRouter(prefix="/posts", tags=["posts"])


# Post Management
@router.post("")
async def create_post():
    return {"message": "create post"}


@router.get("/{post_id}")
async def get_post(post_id: str):
    return {"message": f"get post {post_id}"}


@router.put("/{post_id}")
async def update_post(post_id: str):
    return {"message": f"update post {post_id}"}


@router.delete("/{post_id}")
async def delete_post(post_id: str):
    return {"message": f"delete post {post_id}"}


@router.get("")
async def list_posts():
    return {"message": "list posts"}


@router.get("/users/{user_id}")
async def list_user_posts(user_id: str):
    return {"message": f"list posts of user {user_id}"}
