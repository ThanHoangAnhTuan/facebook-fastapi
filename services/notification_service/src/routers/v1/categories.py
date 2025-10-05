from fastapi import APIRouter

router = APIRouter(prefix="/notifications/categories", tags=["Notification Categories"])


@router.get("")
async def list_categories():
    return {"message": "list categories"}


@router.get("/{category}/unread")
async def category_unread(category: str):
    return {"message": f"unread in {category}"}


@router.put("/{category}/settings")
async def category_settings(category: str):
    return {"message": f"update category settings {category}"}
