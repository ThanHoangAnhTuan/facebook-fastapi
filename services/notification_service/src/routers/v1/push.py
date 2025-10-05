from fastapi import APIRouter

router = APIRouter(prefix="/notifications/push", tags=["Push Notifications"])


@router.post("/subscribe")
async def push_subscribe():
    return {"message": "push subscribe"}


@router.delete("/unsubscribe")
async def push_unsubscribe():
    return {"message": "push unsubscribe"}


@router.post("/send")
async def push_send():
    return {"message": "push send"}
