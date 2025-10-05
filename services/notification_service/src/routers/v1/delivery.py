from fastapi import APIRouter

router = APIRouter(prefix="/notifications", tags=["Delivery Status"])


@router.get("/{notification_id}/delivery")
async def delivery_status(notification_id: str):
    return {"message": f"delivery status {notification_id}"}


@router.get("/delivery/stats")
async def delivery_stats():
    return {"message": "delivery stats"}


@router.post("/{notification_id}/retry")
async def delivery_retry(notification_id: str):
    return {"message": f"retry delivery {notification_id}"}
