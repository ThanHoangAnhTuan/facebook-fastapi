from fastapi import APIRouter

router = APIRouter(prefix="/admin/dashboard", tags=["admin-dashboard"])


@router.get("")
async def dashboard_overview():
    return {"message": "admin dashboard overview"}


@router.get("/stats")
async def dashboard_stats():
    return {"message": "admin dashboard stats"}


@router.get("/metrics")
async def dashboard_metrics():
    return {"message": "admin dashboard metrics"}


@router.get("/widgets")
async def dashboard_widgets():
    return {"message": "admin dashboard widgets"}
