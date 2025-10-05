from fastapi import APIRouter

router = APIRouter(prefix="/users/{user_id}/profile", tags=["profiles"])


@router.get("")
async def get_profile(user_id: str):
    return {"message": f"get profile of {user_id}"}


@router.put("")
async def update_profile(user_id: str):
    return {"message": f"update profile of {user_id}"}


@router.post("/avatar")
async def upload_avatar(user_id: str):
    return {"message": f"upload avatar for {user_id}"}


@router.post("/cover")
async def upload_cover(user_id: str):
    return {"message": f"upload cover for {user_id}"}


@router.put("/bio")
async def update_bio(user_id: str):
    return {"message": f"update bio for {user_id}"}


@router.get("/public")
async def get_public_profile(user_id: str):
    return {"message": f"get public profile of {user_id}"}
