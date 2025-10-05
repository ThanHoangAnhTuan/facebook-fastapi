from fastapi import APIRouter

router = APIRouter(tags=["message-search"])


@router.get("/conversations/{conversation_id}/search")
async def search_in_conversation(conversation_id: str, q: str):
    return {"message": f"search for '{q}' in conversation {conversation_id}"}


@router.get("/messages/search")
async def search_all_messages(q: str):
    return {"message": f"search for '{q}' in all messages"}


@router.get("/messages/search/media")
async def search_media_in_messages(q: str):
    return {"message": f"search for media '{q}' in all messages"}
