from fastapi import APIRouter

router = APIRouter(prefix="/notifications/templates", tags=["Notification Templates"])


@router.get("")
async def list_templates():
    return {"message": "list templates"}


@router.post("")
async def create_template():
    return {"message": "create template"}


@router.put("/{template_id}")
async def update_template(template_id: str):
    return {"message": f"update template {template_id}"}


@router.delete("/{template_id}")
async def delete_template(template_id: str):
    return {"message": f"delete template {template_id}"}
