from fastapi import APIRouter

router = APIRouter(prefix="/timeline", tags=["timeline"])


@router.get("")
async def get_my_timeline():
    return {"message": "get my timeline"}


@router.get("/users/{user_id}")
async def get_user_timeline(user_id: str):
    return {"message": "get user timeline", "user_id": user_id}


@router.put("/settings")
async def update_timeline_settings():
    return {"message": "update timeline settings"}
