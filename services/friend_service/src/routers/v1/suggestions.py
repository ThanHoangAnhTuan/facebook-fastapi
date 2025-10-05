from fastapi import APIRouter

router = APIRouter(prefix="/friend-suggestions", tags=["friend-suggestions"])


@router.get("")
async def list_suggestions():
    return {"message": "list friend suggestions"}


@router.post("/{user_id}/dismiss")
async def dismiss_suggestion(user_id: str):
    return {"message": "dismiss suggestion", "user_id": user_id}


@router.get("/mutual-friends")
async def suggestions_mutual_friends():
    return {"message": "mutual friends suggestions"}


@router.get("/contacts")
async def suggestions_from_contacts():
    return {"message": "contacts based suggestions"}
