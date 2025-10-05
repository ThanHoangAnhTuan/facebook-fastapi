from fastapi import APIRouter

router = APIRouter(prefix="", tags=["Comment History"])


@router.get("/users/{user_id}/comments")
async def get_user_comments(user_id: str):
    return {"message": f"get comments of user {user_id}"}


@router.get("/users/me/comments/recent")
async def get_my_recent_comments():
    return {"message": "get my comments"}
