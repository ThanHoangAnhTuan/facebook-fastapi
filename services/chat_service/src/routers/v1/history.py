from fastapi import APIRouter

router = APIRouter(prefix="/conversations", tags=["history-backup"])


@router.get("/{conversation_id}/export")
async def export_history(conversation_id: str):
    return {"message": f"export history for conversation {conversation_id}"}


@router.post("/{conversation_id}/backup")
async def backup_conversation(conversation_id: str):
    return {"message": f"backup conversation {conversation_id}"}


@router.get("/archived")
async def get_archived_conversations():
    return {"message": "get archived conversations"}
