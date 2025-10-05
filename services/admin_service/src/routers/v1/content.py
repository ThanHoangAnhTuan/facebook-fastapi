from fastapi import APIRouter

router = APIRouter(prefix="/admin/content", tags=["admin-content"])


@router.get("/reported")
async def list_reported_content():
    return {"message": "admin list reported content"}


@router.get("/pending")
async def list_pending_content():
    return {"message": "admin list pending content"}


@router.put("/{content_id}/approve")
async def approve_content(content_id: str):
    return {"message": "admin approve content", "content_id": content_id}


@router.put("/{content_id}/reject")
async def reject_content(content_id: str):
    return {"message": "admin reject content", "content_id": content_id}


@router.delete("/{content_id}")
async def delete_content(content_id: str):
    return {"message": "admin delete content", "content_id": content_id}


@router.put("/{content_id}/flag")
async def flag_content(content_id: str):
    return {"message": "admin flag content", "content_id": content_id}
