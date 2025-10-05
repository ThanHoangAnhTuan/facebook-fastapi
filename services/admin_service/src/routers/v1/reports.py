from fastapi import APIRouter

router = APIRouter(prefix="/admin/reports", tags=["admin-reports"])


@router.get("")
async def list_reports():
    return {"message": "admin list reports"}


@router.get("/{report_id}")
async def get_report(report_id: str):
    return {"message": "admin get report", "report_id": report_id}


@router.put("/{report_id}/status")
async def update_report_status(report_id: str):
    return {"message": "admin update report status", "report_id": report_id}


@router.post("/{report_id}/action")
async def process_report_action(report_id: str):
    return {"message": "admin process report action", "report_id": report_id}


@router.put("/{report_id}/assign")
async def assign_report(report_id: str):
    return {"message": "admin assign report", "report_id": report_id}
