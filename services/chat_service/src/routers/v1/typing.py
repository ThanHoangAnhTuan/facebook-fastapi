from fastapi import APIRouter

router = APIRouter(prefix="/conversations/{conversation_id}/typing", tags=["typing"])


@router.post("/start")
async def typing_start(conversation_id: str):
    return {"message": f"typing start in {conversation_id}"}


@router.post("/stop")
async def typing_stop(conversation_id: str):
    return {"message": f"typing stop in {conversation_id}"}


@router.get("")
async def typing_status(conversation_id: str):
    return {"message": f"typing status in {conversation_id}"}
