from fastapi import APIRouter

router = APIRouter(prefix="/messages", tags=["attachments"])


@router.post("/{message_id}/attachments")
async def add_attachment(message_id: str):
    return {"message": f"add attachment for message {message_id}"}


@router.get("/{message_id}/attachments")
async def list_attachments(message_id: str):
    return {"message": f"list attachments for message {message_id}"}


@router.delete("/{message_id}/attachments/{attachment_id}")
async def delete_attachment(message_id: str, attachment_id: str):
    return {"message": f"delete attachment {attachment_id} for message {message_id}"}
