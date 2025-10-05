from fastapi import APIRouter

router = APIRouter(prefix="/chat/ws", tags=["ws"])


@router.get("/connect")
async def ws_connect():
    return {"message": "chat ws connect"}


@router.post("/send")
async def ws_send():
    return {"message": "chat ws send"}


@router.get("/status")
async def ws_status():
    return {"message": "chat ws status"}
