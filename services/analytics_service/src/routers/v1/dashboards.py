from fastapi import APIRouter

router = APIRouter(prefix="/analytics/dashboards", tags=["analytics-dashboards"])


@router.get("")
async def list_dashboards():
    return {"message": "list dashboards"}


@router.get("/{dashboard_id}")
async def get_dashboard(dashboard_id: str):
    return {"message": "get dashboard", "dashboard_id": dashboard_id}


@router.post("")
async def create_dashboard():
    return {"message": "create dashboard"}


@router.put("/{dashboard_id}")
async def update_dashboard(dashboard_id: str):
    return {"message": "update dashboard", "dashboard_id": dashboard_id}


@router.delete("/{dashboard_id}")
async def delete_dashboard(dashboard_id: str):
    return {"message": "delete dashboard", "dashboard_id": dashboard_id}
