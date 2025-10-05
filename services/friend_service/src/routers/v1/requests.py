from fastapi import APIRouter

router = APIRouter(prefix="/friend-requests", tags=["friend-requests"])


@router.post("")
async def send_friend_request():
    return {"message": "send friend request"}


@router.get("/sent")
async def list_sent_requests():
    return {"message": "list sent friend requests"}


@router.get("/received")
async def list_received_requests():
    return {"message": "list received friend requests"}


@router.put("/{request_id}/accept")
async def accept_request(request_id: str):
    return {"message": "accept friend request", "request_id": request_id}


@router.put("/{request_id}/reject")
async def reject_request(request_id: str):
    return {"message": "reject friend request", "request_id": request_id}


@router.delete("/{request_id}")
async def cancel_request(request_id: str):
    return {"message": "cancel friend request", "request_id": request_id}
