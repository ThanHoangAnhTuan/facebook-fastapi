from fastapi import APIRouter

router = APIRouter(prefix="/reactions/live", tags=["Realtime"])


@router.get("/posts/{post_id}")
async def websocket_post_reactions():
    return {"message": "websocket post reactions"}


@router.get("/comments/{comment_id}")
async def websocket_comment_reactions():
    return {"message": "websocket comment reactions"}
