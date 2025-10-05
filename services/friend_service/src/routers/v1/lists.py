from fastapi import APIRouter

router = APIRouter(prefix="/friend-lists", tags=["friend-lists"])


@router.post("")
async def create_friend_list():
    return {"message": "create friend list"}


@router.get("")
async def list_friend_lists():
    return {"message": "list friend lists"}


@router.put("/{list_id}")
async def update_friend_list(list_id: str):
    return {"message": "update friend list", "list_id": list_id}


@router.delete("/{list_id}")
async def delete_friend_list(list_id: str):
    return {"message": "delete friend list", "list_id": list_id}


@router.post("/{list_id}/members")
async def add_friend_to_list(list_id: str):
    return {"message": "add friend to list", "list_id": list_id}


@router.delete("/{list_id}/members/{user_id}")
async def remove_friend_from_list(list_id: str, user_id: str):
    return {
        "message": "remove friend from list",
        "list_id": list_id,
        "user_id": user_id,
    }
