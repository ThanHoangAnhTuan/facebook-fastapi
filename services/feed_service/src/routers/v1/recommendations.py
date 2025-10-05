from fastapi import APIRouter

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/posts")
async def recommend_posts():
    return {"message": "recommend posts"}


@router.get("/users")
async def recommend_users():
    return {"message": "recommend users"}


@router.get("/groups")
async def recommend_groups():
    return {"message": "recommend groups"}


@router.post("/feedback")
async def recommendation_feedback():
    return {"message": "recommendation feedback"}
