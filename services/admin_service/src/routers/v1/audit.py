from fastapi import APIRouter

router = APIRouter(prefix="/admin/audit", tags=["admin-audit"])


@router.get("")
async def list_audit_logs():
    return {"message": "admin list audit logs"}


@router.get("/{log_id}")
async def get_audit_log(log_id: str):
    return {"message": "admin get audit log", "log_id": log_id}


@router.get("/users/{user_id}")
async def user_audit_logs(user_id: str):
    return {"message": "admin user audit logs", "user_id": user_id}


@router.get("/actions/{action}")
async def action_audit_logs(action: str):
    return {"message": "admin action audit logs", "action": action}
