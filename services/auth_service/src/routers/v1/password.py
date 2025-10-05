from fastapi import APIRouter

router = APIRouter(prefix="/auth/password", tags=["password"])


@router.post("/forgot")
async def forgot_password():
    return {"message": "forgot password"}


@router.post("/reset")
async def reset_password():
    return {"message": "reset password"}


@router.put("/change")
async def change_password():
    return {"message": "change password"}


@router.post("/verify")
async def verify_password():
    return {"message": "verify password"}
