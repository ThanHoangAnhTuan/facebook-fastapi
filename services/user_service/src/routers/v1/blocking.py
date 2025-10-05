from fastapi import APIRouter

router = APIRouter(tags=["blocking"])


@router.post("/users/{user_id}/block")
async def block_user(user_id: str):
    return {"message": f"block user {user_id}"}


@router.delete("/users/{user_id}/block")
async def unblock_user(user_id: str):
    return {"message": f"unblock user {user_id}"}


@router.get("/users/me/blocked")
async def list_blocked():
    return {"message": "list blocked users of me"}


@router.post("/users/{user_id}/report")
async def report_user(user_id: str):
    return {"message": f"report user {user_id}"}
