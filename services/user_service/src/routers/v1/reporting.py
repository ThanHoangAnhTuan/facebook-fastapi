from fastapi import APIRouter

router = APIRouter(tags=["reporting"])


@router.post("/users/{user_id}/report")
async def report_user(user_id: str):
    return {"message": f"report user {user_id}"}
