from fastapi import APIRouter

router = APIRouter(
    prefix="/messages/{message_id}/reactions", tags=["message-reactions"]
)


@router.post("")
async def react_to_message(message_id: str):
    return {"message": f"react to message {message_id}"}


@router.get("")
async def get_message_reactions(message_id: str):
    return {"message": f"get reactions for message {message_id}"}


@router.delete("/me")
async def delete_my_reaction(message_id: str):
    return {"message": f"delete my reaction from message {message_id}"}
