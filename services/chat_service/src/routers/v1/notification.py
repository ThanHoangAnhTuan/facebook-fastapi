from fastapi import APIRouter

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.put("/{conversation_id}/notifications")
async def update_notification_settings(conversation_id: str):
    return {"message": f"update notification settings for {conversation_id}"}


@router.get("/{conversation_id}/notifications")
async def get_notification_settings(conversation_id: str):
    return {"message": f"get notification settings for {conversation_id}"}
