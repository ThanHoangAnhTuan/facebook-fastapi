from fastapi import APIRouter

router = APIRouter(prefix="/posts/drafts", tags=["drafts"])


@router.post("")
async def create_draft():
    return {"message": "create draft"}


@router.get("")
async def list_drafts():
    return {"message": "list drafts"}


@router.get("/{draft_id}")
async def get_draft(draft_id: str):
    return {"message": f"get draft {draft_id}"}


@router.put("/{draft_id}")
async def update_draft(draft_id: str):
    return {"message": f"update draft {draft_id}"}


@router.delete("/{draft_id}")
async def delete_draft(draft_id: str):
    return {"message": f"delete draft {draft_id}"}


@router.post("/{draft_id}/publish")
async def publish_draft(draft_id: str):
    return {"message": f"publish draft {draft_id}"}
