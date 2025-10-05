from fastapi import APIRouter

router = APIRouter(prefix="/reactions/aggregations", tags=["reactions"])


@router.get("/posts/{post_id}")
async def aggregate_post_reactions(post_id: str):
    return {"message": f"aggregate reactions for post {post_id}"}


@router.get("/users/{user_id}")
async def aggregate_user_reactions(user_id: str):
    return {"message": f"aggregate reactions for user {user_id}"}
