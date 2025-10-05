from fastapi import APIRouter

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.post("")
async def create_conversation():
    return {"message": "create conversation"}


@router.get("")
async def list_conversations():
    return {"message": "list conversations"}


@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str):
    return {"message": f"get conversation {conversation_id}"}


@router.put("/{conversation_id}")
async def update_conversation(conversation_id: str):
    return {"message": f"update conversation {conversation_id}"}


@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str):
    return {"message": f"delete conversation {conversation_id}"}
