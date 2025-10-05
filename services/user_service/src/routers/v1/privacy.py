from fastapi import APIRouter

router = APIRouter(prefix="/users/{user_id}/privacy", tags=["privacy"])


@router.get("")
async def get_privacy(user_id: str):
    return {"message": f"get privacy of {user_id}"}


@router.put("")
async def update_privacy(user_id: str):
    return {"message": f"update privacy of {user_id}"}


@router.put("/posts")
async def update_posts_privacy(user_id: str):
    return {"message": f"update posts privacy of {user_id}"}


@router.put("/profile")
async def update_profile_privacy(user_id: str):
    return {"message": f"update profile privacy of {user_id}"}
