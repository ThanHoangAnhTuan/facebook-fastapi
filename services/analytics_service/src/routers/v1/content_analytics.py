from fastapi import APIRouter

router = APIRouter(prefix="/analytics/content", tags=["analytics-content"])


@router.get("/engagement")
async def content_engagement():
    return {"message": "analytics content engagement"}


@router.get("/performance")
async def content_performance():
    return {"message": "analytics content performance"}


@router.get("/trending")
async def content_trending():
    return {"message": "analytics content trending"}


@router.get("/viral")
async def content_viral():
    return {"message": "analytics content viral"}
