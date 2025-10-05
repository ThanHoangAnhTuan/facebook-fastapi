from fastapi import APIRouter

router = APIRouter(tags=["message-status"])


@router.put("/messages/{message_id}/read")
async def mark_message_as_read(message_id: str):
    return {"message": f"mark message {message_id} as read"}


@router.get("/messages/{message_id}/status")
async def get_message_status(message_id: str):
    return {"message": f"status of message {message_id}"}


@router.get("/conversations/{conversation_id}/unread")
async def get_unread_messages(conversation_id: str):
    return {"message": f"unread messages in conversation {conversation_id}"}
