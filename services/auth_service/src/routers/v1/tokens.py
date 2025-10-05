from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["tokens"])


@router.post("/refresh")
async def refresh():
    return {"message": "refresh ok"}


@router.delete("/revoke")
async def revoke():
    return {"message": "revoke ok"}


@router.get("/tokens")
async def list_tokens():
    return {"tokens": []}


@router.delete("/tokens/{token_id}")
async def delete_token(token_id: str):
    return {"message": "token deleted", "token_id": token_id}
