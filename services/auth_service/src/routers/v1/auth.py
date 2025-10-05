from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
async def register():
    return {"message": "register ok"}


@router.post("/login")
async def login():
    return {"message": "login ok"}


@router.post("/logout")
async def logout():
    return {"message": "logout ok"}
