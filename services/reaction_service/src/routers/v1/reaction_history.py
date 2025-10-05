from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["Reaction History"])


@router.get("/{user_id}/reactions")
async def user_reactions(user_id: str):
    return {"message": f"reactions of user {user_id}"}


@router.get("/me/reactions/recent")
async def my_recent_reactions():
    return {"message": "my recent reactions"}


@router.get("/me/reactions/posts")
async def my_reacted_posts():
    return {"message": "my reacted posts"}
