from fastapi import APIRouter

router = APIRouter(prefix="/notifications/ws", tags=["Realtime"])


@router.get("/connect")
async def ws_connect():
    return {"message": "ws connect"}


@router.post("/send")
async def ws_send():
    return {"message": "ws send"}


@router.get("/status")
async def ws_status():
    return {"message": "ws status"}
