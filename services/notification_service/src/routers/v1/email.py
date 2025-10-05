from fastapi import APIRouter

router = APIRouter(prefix="/notifications/email", tags=["Email Notifications"])


@router.post("/send")
async def email_send():
    return {"message": "email send"}


@router.get("/history")
async def email_history():
    return {"message": "email history"}


@router.put("/verify")
async def email_verify():
    return {"message": "email verify"}
