from fastapi import APIRouter

router = APIRouter(prefix="/auth/oauth", tags=["oauth"])


@router.get("/google")
async def oauth_google():
    return {"message": "oauth google"}


@router.get("/facebook")
async def oauth_facebook():
    return {"message": "oauth facebook"}


@router.get("/github")
async def oauth_github():
    return {"message": "oauth github"}


@router.post("/callback")
async def oauth_callback():
    return {"message": "oauth callback"}
