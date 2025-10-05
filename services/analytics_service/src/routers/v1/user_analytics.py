from fastapi import APIRouter

router = APIRouter(prefix="/analytics/users", tags=["analytics-users"])


@router.get("/active")
async def users_active():
    return {"message": "analytics users active"}


@router.get("/retention")
async def users_retention():
    return {"message": "analytics users retention"}


@router.get("/churn")
async def users_churn():
    return {"message": "analytics users churn"}


@router.get("/segmentation")
async def users_segmentation():
    return {"message": "analytics users segmentation"}


@router.get("/lifetime-value")
async def users_lifetime_value():
    return {"message": "analytics users lifetime value"}
