from fastapi import APIRouter

router = APIRouter(prefix="/analytics/performance", tags=["analytics-performance"])


@router.get("/api")
async def performance_api():
    return {"message": "analytics api performance"}


@router.get("/database")
async def performance_database():
    return {"message": "analytics database performance"}


@router.get("/cache")
async def performance_cache():
    return {"message": "analytics cache performance"}
