from fastapi import APIRouter

router = APIRouter(prefix="/admin/analytics", tags=["admin-analytics"])


@router.get("/users")
async def analytics_users():
    return {"message": "admin analytics users"}


@router.get("/content")
async def analytics_content():
    return {"message": "admin analytics content"}


@router.get("/engagement")
async def analytics_engagement():
    return {"message": "admin analytics engagement"}


@router.get("/revenue")
async def analytics_revenue():
    return {"message": "admin analytics revenue"}


@router.get("/performance")
async def analytics_performance():
    return {"message": "admin analytics performance"}
