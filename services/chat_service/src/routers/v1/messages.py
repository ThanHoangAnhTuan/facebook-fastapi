from fastapi import APIRouter

router = APIRouter(prefix="", tags=["messages"])


@router.post("/conversations/{conversation_id}/messages")
async def send_message(conversation_id: str):
    return {"message": f"send message in {conversation_id}"}


@router.get("/conversations/{conversation_id}/messages")
async def list_messages(conversation_id: str):
    return {"message": f"list messages in {conversation_id}"}


@router.get("/messages/{message_id}")
async def get_message(conversation_id: str, message_id: str):
    return {"message": f"get message {message_id}"}


@router.put("/messages/{message_id}")
async def update_message(conversation_id: str, message_id: str):
    return {"message": f"update message {message_id}"}


@router.delete("/messages/{message_id}")
async def delete_message(conversation_id: str, message_id: str):
    return {"message": f"delete message {message_id}"}
