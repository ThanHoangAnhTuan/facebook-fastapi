from fastapi import APIRouter

router = APIRouter(prefix="/analytics/metrics", tags=["analytics-metrics"])


@router.post("/track")
async def track_metric():
    return {"message": "track metric"}


@router.get("")
async def list_metrics():
    return {"message": "list metrics"}


@router.get("/kpi")
async def kpi_metrics():
    return {"message": "kpi metrics"}


@router.get("/custom")
async def custom_metrics():
    return {"message": "custom metrics"}


@router.post("/custom")
async def create_custom_metric():
    return {"message": "create custom metric"}
