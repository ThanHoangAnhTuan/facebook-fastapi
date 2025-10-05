from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])


@router.post("")
async def create_user():
    return {"message": "user created"}


@router.get("/{user_id}")
async def get_user(user_id: str):
    return {"message": f"get user {user_id}"}


@router.put("/{user_id}")
async def update_user(user_id: str):
    return {"message": f"update user {user_id}"}


@router.delete("/{user_id}")
async def delete_user(user_id: str):
    return {"message": f"delete user {user_id}"}


@router.get("")
async def list_users():
    return {"message": "list users"}


@router.get("/me")
async def get_me():
    return {"message": "get current user"}
