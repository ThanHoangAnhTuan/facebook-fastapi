from fastapi import APIRouter

router = APIRouter(prefix="/auth/permissions", tags=["permissions"])


@router.get("")
async def get_permissions():
    return {"message": "get permissions"}


@router.post("/check")
async def check_permissions():
    return {"message": "check permissions"}
