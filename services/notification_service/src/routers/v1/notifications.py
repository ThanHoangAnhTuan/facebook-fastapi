from fastapi import APIRouter

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("")
async def list_notifications():
    return {"message": "list notifications"}


@router.get("/{notification_id}")
async def get_notification(notification_id: str):
    return {"message": f"get notification {notification_id}"}


@router.put("/{notification_id}/read")
async def mark_read(notification_id: str):
    return {"message": f"mark read {notification_id}"}


@router.put("/read-all")
async def mark_read_all():
    return {"message": "mark all read"}


@router.delete("/{notification_id}")
async def delete_notification(notification_id: str):
    return {"message": f"delete notification {notification_id}"}
