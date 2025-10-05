from fastapi import APIRouter

router = APIRouter(prefix="/conversations", tags=["groups"])


@router.post("/groups")
async def create_group():
    return {"message": "create group chat"}


@router.post("/{conversation_id}/participants")
async def add_participant(conversation_id: str):
    return {"message": f"add participant to {conversation_id}"}


@router.delete("/{conversation_id}/participants/{user_id}")
async def remove_participant(conversation_id: str, user_id: str):
    return {"message": f"remove {user_id} from {conversation_id}"}


@router.put("/{conversation_id}/admin")
async def update_admin(conversation_id: str):
    return {"message": f"update admin in {conversation_id}"}


@router.post("/{conversation_id}/leave")
async def leave_group(conversation_id: str):
    return {"message": f"leave group {conversation_id}"}
