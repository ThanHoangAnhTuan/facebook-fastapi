from fastapi import APIRouter

router = APIRouter(prefix="/analytics/export", tags=["analytics-export"])


@router.post("/csv")
async def export_csv():
    return {"message": "export csv"}


@router.post("/json")
async def export_json():
    return {"message": "export json"}


@router.post("/excel")
async def export_excel():
    return {"message": "export excel"}


@router.get("/status/{export_id}")
async def export_status(export_id: str):
    return {"message": "export status", "export_id": export_id}
