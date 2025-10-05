from fastapi import APIRouter

router = APIRouter(prefix="/friends", tags=["friends"])


@router.get("")
async def list_my_friends():
    return {"message": "list my friends"}


@router.get("/{user_id}")
async def friendship_status(user_id: str):
    return {"message": "friendship status", "user_id": user_id}


@router.delete("/{user_id}")
async def unfriend_user(user_id: str):
    return {"message": "unfriend user", "user_id": user_id}


@router.get("/users/{user_id}/friends")
async def list_user_friends(user_id: str):
    return {"message": "list user friends", "user_id": user_id}
