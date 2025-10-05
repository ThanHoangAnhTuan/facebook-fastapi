from fastapi import APIRouter

router = APIRouter(prefix="/notifications/sms", tags=["SMS Notifications"])


@router.post("/send")
async def sms_send():
    return {"message": "sms send"}


@router.get("/history")
async def sms_history():
    return {"message": "sms history"}


@router.put("/verify")
async def sms_verify():
    return {"message": "sms verify"}
