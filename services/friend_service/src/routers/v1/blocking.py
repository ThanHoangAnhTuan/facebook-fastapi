from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["blocking"])


@router.post("/{user_id}/block")
async def block_user(user_id: str):
    return {"message": "block user", "user_id": user_id}


@router.delete("/{user_id}/block")
async def unblock_user(user_id: str):
    return {"message": "unblock user", "user_id": user_id}


@router.get("/me/blocked")
async def my_blocked_users():
    return {"message": "my blocked users"}


@router.post("/{user_id}/restrict")
async def restrict_user(user_id: str):
    return {"message": "restrict user", "user_id": user_id}


@router.delete("/{user_id}/restrict")
async def unrestrict_user(user_id: str):
    return {"message": "unrestrict user", "user_id": user_id}
