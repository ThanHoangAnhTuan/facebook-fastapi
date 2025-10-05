from fastapi import APIRouter

router = APIRouter(prefix="/auth/verify", tags=["verify"])


@router.post("/email")
async def send_verify_email():
    return {"message": "send verify email"}


@router.get("/email/{token}")
async def verify_email(token: str):
    return {"message": f"verify email {token}"}


@router.post("/phone")
async def send_verify_phone():
    return {"message": "send verify phone"}


@router.post("/phone/confirm")
async def confirm_phone():
    return {"message": "confirm phone"}
