from fastapi import APIRouter

router = APIRouter(prefix="/admin", tags=["admin-permissions"])


@router.get("/permissions")
async def list_permissions():
    return {"message": "admin list permissions"}


@router.post("/permissions")
async def create_permission():
    return {"message": "admin create permission"}


@router.put("/permissions/{permission_id}")
async def update_permission(permission_id: str):
    return {"message": "admin update permission", "permission_id": permission_id}


@router.delete("/permissions/{permission_id}")
async def delete_permission(permission_id: str):
    return {"message": "admin delete permission", "permission_id": permission_id}


@router.get("/roles")
async def list_roles():
    return {"message": "admin list roles"}


@router.post("/roles")
async def create_role():
    return {"message": "admin create role"}
