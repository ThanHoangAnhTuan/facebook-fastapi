from fastapi import APIRouter

router = APIRouter(prefix="/posts/{post_id}", tags=["Post Reactions"])


@router.post("/reactions")
async def react_post(post_id: str):
    return {"message": f"react to post {post_id}"}


@router.get("/reactions")
async def list_post_reactions(post_id: str):
    return {"message": f"list reactions of post {post_id}"}


@router.delete("/reactions/me")
async def remove_my_post_reaction(post_id: str):
    return {"message": f"remove my reaction from post {post_id}"}


@router.get("/reactions/summary")
async def post_reactions_summary(post_id: str):
    return {"message": f"summary reactions of post {post_id}"}
