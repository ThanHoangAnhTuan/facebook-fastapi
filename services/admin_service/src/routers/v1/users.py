from fastapi import APIRouter

router = APIRouter(prefix="/admin/users", tags=["admin-users"])


@router.get("")
async def list_users():
    return {"message": "admin list users"}


@router.get("/{user_id}")
async def get_user(user_id: str):
    return {"message": "admin get user", "user_id": user_id}


@router.put("/{user_id}")
async def update_user(user_id: str):
    return {"message": "admin update user", "user_id": user_id}


@router.delete("/{user_id}")
async def delete_user(user_id: str):
    return {"message": "admin delete user", "user_id": user_id}


@router.post("/{user_id}/suspend")
async def suspend_user(user_id: str):
    return {"message": "admin suspend user", "user_id": user_id}


@router.post("/{user_id}/activate")
async def activate_user(user_id: str):
    return {"message": "admin activate user", "user_id": user_id}


@router.put("/{user_id}/role")
async def update_user_role(user_id: str):
    return {"message": "admin update user role", "user_id": user_id}
