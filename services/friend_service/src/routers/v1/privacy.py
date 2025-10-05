from fastapi import APIRouter

router = APIRouter(prefix="/friends/privacy", tags=["friends-privacy"])


@router.put("/friend-requests")
async def privacy_friend_requests():
    return {"message": "update who can send friend requests"}


@router.put("/friend-list")
async def privacy_friend_list():
    return {"message": "update friend list visibility"}


@router.get("")
async def privacy_get():
    return {"message": "get friends privacy settings"}
