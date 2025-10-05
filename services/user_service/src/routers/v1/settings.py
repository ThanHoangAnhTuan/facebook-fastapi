from fastapi import APIRouter

router = APIRouter(prefix="/users/{user_id}/settings", tags=["settings"])


@router.get("")
async def get_settings(user_id: str):
    return {"message": f"get settings of {user_id}"}


@router.put("")
async def update_settings(user_id: str):
    return {"message": f"update settings of {user_id}"}


@router.put("/notifications")
async def update_notifications(user_id: str):
    return {"message": f"update notifications settings of {user_id}"}


@router.put("/language")
async def update_language(user_id: str):
    return {"message": f"update language of {user_id}"}


@router.put("/timezone")
async def update_timezone(user_id: str):
    return {"message": f"update timezone of {user_id}"}
