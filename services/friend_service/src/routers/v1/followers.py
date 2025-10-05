from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["followers"])


@router.post("/{user_id}/follow")
async def follow_user(user_id: str):
    return {"message": "follow user", "user_id": user_id}


@router.delete("/{user_id}/follow")
async def unfollow_user(user_id: str):
    return {"message": "unfollow user", "user_id": user_id}


@router.get("/{user_id}/followers")
async def list_followers(user_id: str):
    return {"message": "list followers", "user_id": user_id}


@router.get("/{user_id}/following")
async def list_following(user_id: str):
    return {"message": "list following", "user_id": user_id}


@router.get("/me/followers")
async def my_followers():
    return {"message": "my followers"}


@router.get("/me/following")
async def my_following():
    return {"message": "my following"}
