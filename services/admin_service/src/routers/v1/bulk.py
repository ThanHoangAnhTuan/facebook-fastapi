from fastapi import APIRouter

router = APIRouter(prefix="/admin/bulk", tags=["admin-bulk"])


@router.post("/users/export")
async def bulk_export_users():
    return {"message": "admin bulk export users"}


@router.post("/users/import")
async def bulk_import_users():
    return {"message": "admin bulk import users"}


@router.post("/content/delete")
async def bulk_delete_content():
    return {"message": "admin bulk delete content"}


@router.post("/notifications")
async def bulk_send_notifications():
    return {"message": "admin bulk send notifications"}
